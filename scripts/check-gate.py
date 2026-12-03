#!/usr/bin/env python3
"""Confere um relatório JSON do gate contra o repositório auditado.

Reabre arquivos citados, repete buscas e compara o commit. Não executa comandos do projeto,
não usa rede e não abre .env*. Não prova que um comando foi mesmo executado nem que uma
aprovação é autêntica: esses itens saem em "nao_conferidas"."""
import argparse
import datetime as dt
import fnmatch
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = '1.3'
STATUS = ('PASS', 'FAIL', 'NÃO VERIFICADO', 'N/A')
PENDING_TYPES = ('LOCAL', 'TESTE', 'AUTORIZACAO', 'AMBIENTE', 'REGISTRO')
# Controles cuja evidência aceita em gate.md inclui teste executado.
NEEDS_COMMAND = {'C04', 'C05', 'C07', 'C11', 'C12', 'C13', 'C16', 'C25', 'C28', 'C29', 'C30'}
# Controles que podem se apoiar só em registro externo ou configuração observada.
RECORD_OK = {'C14', 'C15', 'C18', 'C19', 'C21', 'C22', 'C26', 'C27'}
# Sinais que contradizem um N/A. Um sinal encontrado exige explicação, não reprova sozinho.
SIGNALS = {
    'C12': r'webhook',
    'C13': r'upload|multipart|multer|busboy|formidable',
    'C20': r'openai|anthropic|langchain|generativeai|modelcontextprotocol',
}
CODE = {'.js', '.mjs', '.cjs', '.jsx', '.ts', '.mts', '.cts', '.tsx', '.py', '.rb', '.go', '.php', '.java', '.kt', '.rs', '.cs', '.sql', '.vue', '.svelte'}
IGNORED = ('.claude/', '.agents/', '.codex/', 'node_modules/')


def matrix():
    result = {}
    for line in (ROOT / 'references/gate.md').read_text(encoding='utf-8').splitlines():
        if re.match(r'^\| C\d{2} \|', line):
            cells = [c.strip() for c in line.strip('|').split('|')]
            result[cells[0]] = dict(zip(('E', 'A', 'M', 'S'), cells[2:6]))
    if set(result) != {f'C{i:02d}' for i in range(1, 31)}:
        raise ValueError('Matriz incompleta ou incompatível')
    return result


def never_na():
    """Lê de gate.md os controles que não admitem N/A em cada classe."""
    result = {}
    for line in (ROOT / 'references/gate.md').read_text(encoding='utf-8').splitlines():
        found = re.match(r'^\| (E|A|M|\+S) \| ((?:C\d{2}(?:, )?)+) \|$', line)
        if found:
            result[found[1]] = set(found[2].split(', '))
    if set(result) != {'E', 'A', 'M', '+S'}:
        raise ValueError('Tabela de N/A incompleta')
    return result


def nonempty(value, size=1):
    return isinstance(value, str) and len(value.strip()) >= size


def is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def date(value):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        raise ValueError('data inválida')
    return dt.date.fromisoformat(value)


def secret_file(rel):
    name = rel.rsplit('/', 1)[-1].lower()
    return name.startswith('.env') or name.endswith(('.pem', '.key', '.p12', '.pfx'))


class Repo:
    """Acesso somente leitura aos arquivos versionados do projeto auditado."""

    def __init__(self, root):
        self.root = Path(root).resolve()
        self.head = self.git('rev-parse', 'HEAD').strip()
        self.dirty = bool(self.git('status', '--porcelain').strip())
        names = self.git('ls-files', '-z').split('\0')
        self.files = [n for n in names if n and not n.startswith(IGNORED) and not secret_file(n)]
        self.cache = {}

    def git(self, *args):
        try:
            done = subprocess.run(['git', '-c', 'core.fsmonitor=false', '-C', str(self.root), *args], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=60)
        except (OSError, subprocess.TimeoutExpired) as error:
            raise ValueError('Git indisponível para conferir a raiz') from error
        if done.returncode:
            raise ValueError('A raiz informada não é um repositório Git com commit')
        return done.stdout

    def lines(self, rel):
        if rel not in self.cache:
            path = self.root / rel
            try:
                inside = path.resolve().is_relative_to(self.root)
                ok = inside and path.is_file() and path.stat().st_size <= 1_000_000
                self.cache[rel] = path.read_text(encoding='utf-8', errors='ignore').splitlines() if ok else []
            except OSError:
                self.cache[rel] = []
        return self.cache[rel]

    def count(self, pattern, globs=None, code_only=False):
        regex = re.compile(pattern, re.I)
        total = 0
        for rel in self.files:
            if globs and not any(fnmatch.fnmatch(rel, g) for g in globs):
                continue
            if code_only and Path(rel).suffix not in CODE:
                continue
            total += sum(1 for line in self.lines(rel) if regex.search(line))
        return total


def as_list(value):
    return value if isinstance(value, list) else [] if value is None else [value]


def check_search(item, repo):
    if not nonempty(item.get('padrao'), 3) or len(item['padrao']) > 300 or not is_int(item.get('ocorrencias')):
        return 'busca exige padrao e ocorrencias'
    globs = item.get('caminhos')
    if globs is not None and not (isinstance(globs, list) and globs and all(nonempty(g) for g in globs)):
        return 'caminhos da busca inválidos'
    if repo is None:
        return None
    if globs and not any(fnmatch.fnmatch(rel, g) for rel in repo.files for g in globs):
        return 'a busca não alcança nenhum arquivo versionado'
    try:
        total = repo.count(item['padrao'], globs)
    except re.error:
        return 'padrão de busca inválido'
    return None if total == item['ocorrencias'] else f"busca declara {item['ocorrencias']} ocorrências e o repositório tem {total}"


def check_evidence(value, repo, label, pending, unchecked):
    """Devolve os tipos das evidências válidas e registra os problemas."""
    kinds = []
    for item in as_list(value):
        problem = None
        kind = item.get('tipo') if isinstance(item, dict) else None
        if kind == 'arquivo':
            rel, line, text = item.get('caminho'), item.get('linha'), item.get('trecho')
            if not nonempty(rel) or not is_int(line) or line < 1 or not nonempty(text, 3):
                problem = 'arquivo exige caminho, linha e trecho'
            elif repo is not None:
                rel = rel.replace('\\', '/')
                lines = repo.lines(rel) if rel in repo.files else []
                if not lines:
                    problem = f'{rel} não está entre os arquivos versionados'
                elif line > len(lines) or text.strip() not in lines[line - 1]:
                    problem = f'{rel}:{line} não contém o trecho citado'
        elif kind == 'comando':
            if not nonempty(item.get('comando'), 3) or not is_int(item.get('exit_code')) or not nonempty(item.get('resultado'), 8):
                problem = 'comando exige comando, exit_code e resultado'
            elif item['exit_code'] != item.get('exit_esperado', 0):
                problem = 'comando terminou com código diferente do esperado'
            else:
                unchecked.append(f"{label}: comando {item['comando']}")
        elif kind == 'busca':
            problem = check_search(item, repo)
        elif kind == 'registro':
            try:
                date(item.get('data'))
                ok = nonempty(item.get('origem'), 3) and nonempty(item.get('descricao'), 8)
            except ValueError:
                ok = False
            if ok:
                unchecked.append(f"{label}: registro {item['origem']}")
            else:
                problem = 'registro exige origem, data e descricao'
        else:
            problem = 'evidência deve ser do tipo arquivo, comando, busca ou registro'
        if problem:
            pending.append(f'{label}: {problem}')
        else:
            kinds.append(kind)
    return kinds


def check_na(cid, item, kinds, repo, forbidden, pending):
    if cid in forbidden:
        pending.append(f'{cid}: não admite N/A nesta classe')
    if not nonempty(item.get('justificativa'), 8):
        pending.append(f'{cid}: N/A sem justificativa')
    empty = any(isinstance(e, dict) and e.get('tipo') == 'busca' and e.get('ocorrencias') == 0 for e in as_list(item.get('evidencia')))
    if 'busca' not in kinds or not empty:
        pending.append(f'{cid}: N/A exige busca com zero ocorrências')
    if repo is not None and cid in SIGNALS and not nonempty(item.get('sinais_descartados'), 8):
        total = repo.count(SIGNALS[cid], code_only=True)
        if total:
            pending.append(f'{cid}: N/A contrariado por {total} sinais no código; verifique ou explique em sinais_descartados')


def check_exception(item, today):
    fields = ('responsavel', 'justificativa', 'mitigacao', 'evidencia_mitigacao', 'aprovador', 'registro_aprovacao')
    try:
        return (isinstance(item, dict) and all(nonempty(item.get(k)) for k in fields) and date(item.get('validade')) > today
                and today <= date(item.get('prazo')) <= date(item.get('validade')))
    except ValueError:
        return False


def evaluate(report, repo=None, today=None):
    today = today or dt.date.today()
    if not isinstance(report, dict):
        raise ValueError('Relatório deve ser objeto JSON')
    if report.get('esquema') != SCHEMA:
        raise ValueError(f'esquema deve ser "{SCHEMA}"; relatórios antigos precisam ser refeitos')
    cls = report.get('classe')
    if cls not in ('E', 'A', 'M', 'E+S', 'A+S', 'M+S'):
        raise ValueError('classe inválida')
    base, sensitive = cls[0], cls.endswith('+S')
    blockers, pending, unchecked = [], [], []
    by_type = {t: [] for t in PENDING_TYPES}
    commit = report.get('commit')
    if not all(nonempty(report.get(k)) for k in ('commit', 'ambiente', 'escopo')):
        pending.append('Identificação de commit, ambiente ou escopo ausente')
    if report.get('integral') is not True:
        pending.append('Cobertura integral não declarada')
    if repo is None:
        pending.append('Evidências não conferidas: informe --raiz')
    else:
        if not nonempty(commit, 7) or not repo.head.startswith(commit):
            pending.append('O commit do relatório não é o commit atual da raiz')
        if repo.dirty:
            pending.append('A raiz tem arquivos modificados ou não versionados')
    controls, findings = report.get('controles'), report.get('achados')
    if not isinstance(controls, dict) or not isinstance(findings, list):
        raise ValueError('controles deve ser objeto e achados deve ser lista')
    rules, na = matrix(), never_na()
    forbidden = na[base] | (na['+S'] if sensitive else set())
    if set(controls) - set(rules):
        raise ValueError('ID de controle desconhecido')
    failed_recommended = set()
    for cid, row in rules.items():
        requirement = max((row[base], row['S'] if sensitive else '–'), key=('–', 'R', 'O').index)
        item = controls.get(cid)
        if not isinstance(item, dict):
            pending.append(f'{cid}: cobertura ausente')
            continue
        status = item.get('resultado')
        if status not in STATUS:
            raise ValueError(f'{cid}: resultado inválido')
        if status == 'NÃO VERIFICADO':
            detail = item.get('pendencia')
            if isinstance(detail, dict) and detail.get('tipo') in PENDING_TYPES and nonempty(detail.get('motivo'), 8) and nonempty(detail.get('falta'), 8):
                by_type[detail['tipo']].append(f"{cid}: {detail['falta']}")
                if detail['tipo'] == 'LOCAL':
                    pending.append(f'{cid}: verificação local não concluída')
            elif requirement != '–':
                pending.append(f'{cid}: NÃO VERIFICADO sem tipo, motivo e o que falta')
            if requirement == 'O':
                pending.append(f'{cid}: obrigatório não verificado')
            continue
        if requirement == '–' and status == 'N/A':
            continue
        kinds = check_evidence(item.get('evidencia'), repo, cid, pending, unchecked)
        if status == 'N/A':
            check_na(cid, item, kinds, repo, forbidden, pending)
        elif status == 'PASS':
            if not kinds:
                pending.append(f'{cid}: PASS sem evidência válida')
            elif cid in NEEDS_COMMAND and 'comando' not in kinds:
                pending.append(f'{cid}: PASS exige teste executado')
            elif cid not in RECORD_OK and set(kinds) == {'registro'}:
                pending.append(f'{cid}: registro sozinho não comprova este controle')
        elif requirement == 'O':
            blockers.append(f'{cid}: obrigatório em FAIL')
        else:
            failed_recommended.add(cid)
    covered_failures, seen = set(), set()
    for item in findings:
        if not isinstance(item, dict):
            raise ValueError('Achado inválido')
        fid, priority, confidence, state = (item.get(k) for k in ('id', 'prioridade', 'confianca', 'estado'))
        if not isinstance(fid, str) or not re.fullmatch(r'SEC-\d+', fid) or fid in seen:
            raise ValueError('ID de achado inválido ou duplicado')
        seen.add(fid)
        if (priority not in ('P0', 'P1', 'P2', 'P3', 'INFO') or confidence not in ('confirmada', 'provável', 'potencial')
                or state not in ('aberto', 'aguardando reteste', 'corrigido e retestado', 'falso positivo justificado')):
            raise ValueError(f'{fid}: classificação inválida')
        related = item.get('controles', [])
        if not isinstance(related, list) or any(not isinstance(c, str) or c not in rules for c in related):
            raise ValueError(f'{fid}: controles inválidos')
        kinds = check_evidence(item.get('evidencia'), repo, fid, pending, unchecked)
        if not kinds:
            pending.append(f'{fid}: evidência ausente')
        if priority in ('P0', 'P1', 'P2') and confidence == 'confirmada' and state != 'falso positivo justificado':
            same = item.get('equivalentes')
            if not isinstance(same, dict) or not nonempty(same.get('classificacao'), 8):
                pending.append(f'{fid}: busca de fluxos equivalentes ausente')
            else:
                problem = check_search(same, repo)
                if problem:
                    pending.append(f'{fid}: equivalentes: {problem}')
        if state == 'corrigido e retestado':
            retest = check_evidence(item.get('reteste'), repo, f'{fid} reteste', pending, unchecked)
            if kinds and 'comando' in retest:
                continue
            pending.append(f'{fid}: reteste exige comando executado')
            state = 'aguardando reteste'
        elif state == 'falso positivo justificado':
            if kinds and nonempty(item.get('justificativa'), 8):
                continue
            pending.append(f'{fid}: falso positivo sem prova')
            state = 'aguardando reteste'
        if priority != 'INFO' and kinds:
            covered_failures.update(related)
        if priority in ('P0', 'P1'):
            (pending if confidence == 'potencial' else blockers).append(f'{fid}: {priority} {state}')
        elif priority in ('P2', 'P3') and not check_exception(item.get('excecao'), today):
            pending.append(f'{fid}: exceção P2/P3 ausente, vencida ou incompleta')
    for cid in sorted(failed_recommended - covered_failures):
        pending.append(f'{cid}: FAIL sem triagem vinculada')
    approval = report.get('aprovacao')
    if (not isinstance(approval, dict) or not all(nonempty(approval.get(k)) for k in ('responsavel', 'registro', 'revisao_independente'))
            or approval.get('commit') != commit or approval.get('ambiente') != report.get('ambiente')):
        pending.append('Aprovação humana/revisão independente vinculada ao commit e ambiente ausente')
    else:
        unchecked.append('aprovação humana e revisão independente')
    return {
        'decisao': 'NO-GO' if blockers else 'PENDENTE' if pending else 'GO',
        'bloqueadores': blockers,
        'pendencias': pending,
        'falta_por_tipo': {k: v for k, v in by_type.items() if v},
        'nao_conferidas': unchecked,
        'limite': 'Arquivos, buscas e commit foram conferidos com a raiz informada. Comandos, registros e aprovações são declarações.',
    }


def unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f'Chave JSON duplicada: {key}')
        obj[key] = value
    return obj


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('relatorio', type=Path, help='JSON do gate, salvo fora do projeto auditado')
    parser.add_argument('--raiz', type=Path, help='repositório auditado; sem ele a decisão nunca é GO')
    args = parser.parse_args()
    try:
        data = json.loads(args.relatorio.read_text(encoding='utf-8'), object_pairs_hook=unique_keys)
        result = evaluate(data, Repo(args.raiz) if args.raiz else None)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return {'GO': 0, 'PENDENTE': 2, 'NO-GO': 3}[result['decisao']]
    except (ValueError, OSError, TypeError) as error:
        print(json.dumps({'decisao': 'PENDENTE', 'erro': str(error)}, ensure_ascii=False))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
