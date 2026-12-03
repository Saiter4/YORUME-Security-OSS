#!/usr/bin/env python3
"""Confere um relatório JSON do gate contra o repositório auditado.

Reabre arquivos citados, repete buscas e compara o commit. Não executa comandos do projeto,
não usa rede e não abre .env*. Não prova que um comando foi mesmo executado, que a evidência
é relevante para o controle nem que uma aprovação é autêntica. O que é apenas declarado sai em
"nao_conferidas"."""
import argparse
import datetime as dt
import faulthandler
import fnmatch
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = '1.3'
STATUS = ('PASS', 'FAIL', 'NÃO VERIFICADO', 'N/A')
PENDING_TYPES = ('LOCAL', 'TESTE', 'AUTORIZACAO', 'AMBIENTE', 'REGISTRO')
# Controles cuja evidência aceita em gate.md inclui teste executado.
NEEDS_COMMAND = {'C01', 'C02', 'C03', 'C04', 'C05', 'C07', 'C08', 'C09', 'C10', 'C11', 'C12', 'C13', 'C16', 'C25', 'C28', 'C29', 'C30'}
# Controles que podem se apoiar só em registro: configuração externa, documento ou threat model do relatório.
RECORD_OK = {'C14', 'C15', 'C18', 'C19', 'C21', 'C22', 'C24', 'C26', 'C27'}
# A mesma evidência em mais controles do que isto indica preenchimento em série.
MAX_REUSE = 5
MAX_REPORT_BYTES = 5_000_000
# Sinais que contradizem um N/A. Um sinal encontrado exige explicação, não reprova sozinho.
LOGIN = r'log-?in|sign-?in|getsession|currentuser|authenticate|passport|sess[aã]o|autentica'
SIGNALS = {
    'C04': LOGIN,
    'C05': LOGIN,
    'C07': r'tenant|inquilino|organization_?id|org_?id|workspace_?id',
    'C08': r'postgres|mysql|sqlite|mongodb|mongoose|prisma|drizzle|supabase|knex|sequelize|typeorm|sqlalchemy|psycopg',
    'C10': r'cookie|access-control-|\bcors\b',
    'C11': LOGIN + r'|reset_?password',
    'C12': r'webhook',
    'C13': r'upload|multipart|multer|busboy|formidable',
    'C20': r'openai|anthropic|langchain|generativeai|modelcontextprotocol',
    'C23': r'bcrypt|argon2|scrypt|createhmac|createcipher|hashlib|jsonwebtoken|crypto\.subtle',
    'C28': r'\bfetch\(|axios|requests\.(get|post|request)|urlopen|httpx|sendfile|redirect\(',
    'C30': r'session|sess[aã]o|jsonwebtoken|\bjwt\b|cookie|oauth|reset_?password',
}
CODE = {'.js', '.mjs', '.cjs', '.jsx', '.ts', '.mts', '.cts', '.tsx', '.py', '.rb', '.go', '.php', '.java', '.kt', '.rs', '.cs', '.sql', '.vue', '.svelte'}
MAX_FILE_BYTES = 1_000_000
# Gerados por gerenciadores de pacotes: grandes, podem ficar fora da busca sem esconder código do projeto.
LOCKFILES = {'package-lock.json', 'npm-shrinkwrap.json', 'pnpm-lock.yaml', 'yarn.lock', 'bun.lock', 'poetry.lock', 'uv.lock', 'pipfile.lock', 'cargo.lock', 'composer.lock', 'gemfile.lock', 'go.sum'}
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
        # Arquivos marcados como assume-unchanged ou skip-worktree somem do git status.
        hidden = any(line[:1].islower() or line[:1] == 'S' for line in self.git('ls-files', '-v').splitlines())
        self.dirty = hidden or bool(self.git('status', '--porcelain').strip())
        self.subfolder = self.git('rev-parse', '--show-prefix').strip()
        names = self.git('ls-files', '-z').split('\0')
        self.files = [n for n in names if n and not n.startswith(IGNORED) and not secret_file(n)]
        self.cache = {}
        self.unread = set()

    def git(self, *args):
        # Sem variáveis GIT_* herdadas, hooks, fsmonitor ou escrita no índice.
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith('GIT_')}
        command = ['git', '--no-optional-locks', '-c', 'core.fsmonitor=false', '-c', f'core.hooksPath={os.devnull}', '-C', str(self.root), *args]
        try:
            done = subprocess.run(command, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=60, env=env)
        except (OSError, subprocess.TimeoutExpired) as error:
            raise ValueError('Git indisponível para conferir a raiz') from error
        if done.returncode:
            raise ValueError('A raiz não é um repositório Git com commit, ou o Git recusou a pasta (verifique safe.directory)')
        return done.stdout

    def lines(self, rel):
        if rel not in self.cache:
            path = self.root / rel
            try:
                # Um link, mesmo interno, poderia apontar para .env ou para fora da raiz.
                linked = any(p.is_symlink() for p in (path, *path.parents) if p != self.root and self.root in p.parents)
                ok = not linked and path.resolve().is_relative_to(self.root) and path.is_file()
                if ok and path.stat().st_size > MAX_FILE_BYTES:
                    ok = False
                    if self.is_text(path):
                        self.unread.add(rel)
                self.cache[rel] = path.read_text(encoding='utf-8', errors='ignore').splitlines() if ok else []
            except OSError:
                self.cache[rel] = []
                self.unread.add(rel)
        return self.cache[rel]

    @staticmethod
    def is_text(path):
        if path.suffix in CODE:
            return True
        with path.open('rb') as file:
            return b'\0' not in file.read(8192)

    def gaps(self, globs=None):
        """Arquivos de texto que a última busca deveria cobrir e não leu."""
        return sorted(r for r in self.unread if r.rsplit('/', 1)[-1].lower() not in LOCKFILES
                      and (not globs or any(fnmatch.fnmatch(r, g) for g in globs)))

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
    if not nonempty(item.get('padrao'), 3) or len(item['padrao']) > 300 or not is_int(item.get('ocorrencias')) or item['ocorrencias'] < 0:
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
    except (re.error, OverflowError, RecursionError):
        return 'padrão de busca inválido'
    gaps = repo.gaps(globs)
    if gaps:
        return f"busca incompleta: {len(gaps)} arquivos acima de 1 MB ou ilegíveis não foram lidos ({', '.join(gaps[:3])})"
    return None if total == item['ocorrencias'] else f"busca declara {item['ocorrencias']} ocorrências e o repositório tem {total}"


def check_evidence(value, repo, label, pending, unchecked, today):
    """Devolve os tipos das evidências válidas e registra os problemas."""
    kinds = []
    for item in as_list(value):
        problem = None
        kind = item.get('tipo') if isinstance(item, dict) else None
        if kind == 'arquivo':
            rel, line, text = item.get('caminho'), item.get('linha'), item.get('trecho')
            if not nonempty(rel) or not is_int(line) or line < 1 or not nonempty(text, 8):
                problem = 'arquivo exige caminho, linha e trecho com ao menos 8 caracteres'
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
            elif item['exit_code'] != 0 and not nonempty(item.get('motivo_exit'), 8):
                problem = 'código diferente de zero exige motivo_exit'
            else:
                unchecked.append(f"{label}: comando {item['comando']}")
        elif kind == 'busca':
            problem = check_search(item, repo)
        elif kind == 'registro':
            try:
                ok = date(item.get('data')) <= today and nonempty(item.get('origem'), 3) and nonempty(item.get('descricao'), 8)
            except ValueError:
                ok = False
            if ok:
                unchecked.append(f"{label}: registro {item['origem']}")
            else:
                problem = 'registro exige origem, data não futura e descricao'
        else:
            problem = 'evidência deve ser do tipo arquivo, comando, busca ou registro'
        if problem:
            pending.append(f'{label}: {problem}')
        else:
            kinds.append(kind)
    return kinds


def check_na(cid, item, kinds, repo, forbidden, pending, unchecked):
    if cid in forbidden:
        pending.append(f'{cid}: não admite N/A nesta classe')
    if not nonempty(item.get('justificativa'), 8):
        pending.append(f'{cid}: N/A sem justificativa')
    empty = any(isinstance(e, dict) and e.get('tipo') == 'busca' and e.get('ocorrencias') == 0 and e.get('caminhos') is None for e in as_list(item.get('evidencia')))
    if 'busca' not in kinds or not empty:
        pending.append(f'{cid}: N/A exige busca com zero ocorrências no projeto inteiro, sem caminhos')
    total = repo.count(SIGNALS[cid], code_only=True) if repo is not None and cid in SIGNALS else 0
    if total:
        if nonempty(item.get('sinais_descartados'), 8):
            unchecked.append(f'{cid}: descarte de {total} sinais contrários ao N/A')
        else:
            pending.append(f'{cid}: N/A contrariado por {total} sinais no código; verifique ou explique em sinais_descartados')


def check_equivalents(item, repo):
    if not isinstance(item, dict):
        return 'busca de fluxos equivalentes ausente'
    if nonempty(item.get('nao_se_aplica'), 8):
        return None
    if not nonempty(item.get('classificacao'), 8):
        return 'busca de fluxos equivalentes sem classificacao'
    if item.get('ocorrencias') == 0:
        return 'a busca de equivalentes deve encontrar ao menos o próprio achado'
    return check_search(item, repo)


def check_reuse(controls, pending):
    used = {}
    for cid, item in controls.items():
        if not isinstance(item, dict) or item.get('resultado') not in ('PASS', 'N/A'):
            continue
        for evidence in as_list(item.get('evidencia')):
            used.setdefault(json.dumps(evidence, sort_keys=True, ensure_ascii=False), set()).add(cid)
    for cids in used.values():
        if len(cids) > MAX_REUSE:
            pending.append(f'A mesma evidência se repete em {len(cids)} controles ({", ".join(sorted(cids))}): detalhe o que ela prova em cada um')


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
        raise ValueError(f'esquema deve ser "{SCHEMA}". Relatórios da v1.2.x não são compatíveis: copie templates/gate-report.json e preencha de novo, conforme references/gate.md')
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
            pending.append('A raiz tem arquivos modificados, não versionados ou ocultos do git status')
        if repo.subfolder:
            unchecked.append(f'a raiz é só a subpasta {repo.subfolder} do repositório')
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
        kinds = check_evidence(item.get('evidencia'), repo, cid, pending, unchecked, today)
        if status == 'N/A':
            check_na(cid, item, kinds, repo, forbidden, pending, unchecked)
        elif status == 'PASS':
            if not kinds:
                pending.append(f'{cid}: PASS sem evidência válida')
            elif cid in NEEDS_COMMAND and 'comando' not in kinds:
                pending.append(f'{cid}: PASS exige teste executado')
            elif cid not in RECORD_OK and set(kinds) == {'registro'}:
                pending.append(f'{cid}: registro sozinho não comprova este controle')
            elif set(kinds) == {'busca'}:
                pending.append(f'{cid}: busca sozinha não comprova PASS')
        elif requirement == 'O':
            blockers.append(f'{cid}: obrigatório em FAIL')
        else:
            failed_recommended.add(cid)
    check_reuse(controls, pending)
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
        kinds = check_evidence(item.get('evidencia'), repo, fid, pending, unchecked, today)
        if not kinds:
            pending.append(f'{fid}: evidência ausente')
        if priority in ('P0', 'P1', 'P2') and confidence == 'confirmada' and state != 'falso positivo justificado':
            problem = check_equivalents(item.get('equivalentes'), repo)
            if problem:
                pending.append(f'{fid}: {problem}')
        if state == 'corrigido e retestado':
            retest = check_evidence(item.get('reteste'), repo, f'{fid} reteste', pending, unchecked, today)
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
    if repo is not None and repo.unread:
        unchecked.append(f'{len(repo.unread)} arquivos de texto acima de 1 MB ou ilegíveis ficaram fora das buscas')
    return {
        'decisao': 'NO-GO' if blockers else 'PENDENTE' if pending else 'GO',
        'bloqueadores': blockers,
        'pendencias': pending,
        'falta_por_tipo': {k: v for k, v in by_type.items() if v},
        'nao_conferidas': unchecked,
        'limite': ('Arquivos, buscas e commit foram conferidos na raiz. ' if repo else 'Nada foi conferido sem --raiz. ') + 'A relevância das evidências, comandos, registros e aprovações são declarações.',
    }


def unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f'Chave JSON duplicada: {key}')
        obj[key] = value
    return obj


def failure(message):
    print(json.dumps({'decisao': 'PENDENTE', 'erro': message}, ensure_ascii=False))
    return 2


def judge(args):
    try:
        if args.relatorio.stat().st_size > MAX_REPORT_BYTES:
            raise ValueError('Relatório maior que 5 MB')
        data = json.loads(args.relatorio.read_text(encoding='utf-8-sig'), object_pairs_hook=unique_keys)
        result = evaluate(data, Repo(args.raiz) if args.raiz else None)
    except RecursionError:
        return failure('Relatório com aninhamento excessivo')
    except (ValueError, OSError, TypeError) as error:
        return failure(str(error))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return {'GO': 0, 'PENDENTE': 2, 'NO-GO': 3}[result['decisao']]


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('relatorio', type=Path, help='JSON do gate, salvo fora do projeto auditado')
    parser.add_argument('--raiz', type=Path, help='repositório auditado; sem ele a decisão nunca é GO')
    parser.add_argument('--limite', type=int, default=120, help='segundos até desistir (padrão: 120)')
    parser.add_argument('--interno', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.interno:
        # Encerra este processo mesmo que o pai tenha sido morto. Funciona durante uma regex travada.
        with open(os.devnull, 'w') as sink:
            faulthandler.dump_traceback_later(max(args.limite, 1) + 5, exit=True, file=sink)
            try:
                return judge(args)
            finally:
                faulthandler.cancel_dump_traceback_later()
    # As expressões regulares vêm do relatório e podem não terminar. Um processo filho pode ser encerrado.
    try:
        done = subprocess.run([sys.executable, str(Path(__file__).resolve()), *sys.argv[1:], '--interno'], stdout=subprocess.PIPE, timeout=max(args.limite, 1))
    except subprocess.TimeoutExpired:
        return failure(f'A conferência passou de {args.limite} s. Revise os padrões de busca ou aumente --limite')
    if done.returncode not in (0, 2, 3) or not done.stdout.strip():
        return failure('O validador falhou sem concluir')
    sys.stdout.write(done.stdout.decode('utf-8'))
    return done.returncode


if __name__ == '__main__':
    raise SystemExit(main())
