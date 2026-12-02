#!/usr/bin/env python3
"""Verifica consistência de relatório JSON local. Não audita evidências nem publica."""
import argparse
import datetime as dt
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]

def matrix():
    result = {}
    for line in (ROOT / 'references/gate.md').read_text(encoding='utf-8').splitlines():
        if re.match(r'^\| C\d{2} \|', line):
            cells = [c.strip() for c in line.strip('|').split('|')]
            result[cells[0]] = dict(zip(('E', 'A', 'M', 'S'), cells[2:6]))
    if set(result) != {f'C{i:02d}' for i in range(1, 31)}:
        raise ValueError('Matriz incompleta ou incompatível')
    return result

def nonempty(value):
    return isinstance(value, str) and bool(value.strip())

def date(value):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        raise ValueError('data inválida')
    return dt.date.fromisoformat(value)

def evaluate(report, today=None):
    today = today or dt.date.today()
    if not isinstance(report, dict):
        raise ValueError('Relatório deve ser objeto JSON')
    cls = report.get('classe')
    if cls not in ('E','A','M','E+S','A+S','M+S'):
        raise ValueError('classe inválida')
    base, sensitive = cls[0], cls.endswith('+S')
    blockers, pending = [], []
    if not all(nonempty(report.get(k)) for k in ('commit','ambiente','escopo')):
        pending.append('Identificação de commit, ambiente ou escopo ausente')
    if report.get('integral') is not True:
        pending.append('Cobertura integral não declarada')
    controls = report.get('controles')
    findings = report.get('achados')
    if not isinstance(controls, dict) or not isinstance(findings, list):
        raise ValueError('controles deve ser objeto e achados deve ser lista')
    rules = matrix()
    if set(controls) - set(rules):
        raise ValueError('ID de controle desconhecido')
    failed_recommended = set()
    for cid, row in rules.items():
        requirement = max((row[base], row['S'] if sensitive else '–'), key=('–','R','O').index)
        item = controls.get(cid)
        if not isinstance(item, dict):
            pending.append(f'{cid}: cobertura ausente'); continue
        status = item.get('resultado')
        if status not in ('PASS','FAIL','NÃO VERIFICADO','N/A'):
            raise ValueError(f'{cid}: resultado inválido')
        evidence = nonempty(item.get('evidencia'))
        if status == 'N/A' and not (evidence and nonempty(item.get('justificativa'))):
            pending.append(f'{cid}: N/A sem evidência/justificativa')
        if status == 'PASS' and not evidence:
            pending.append(f'{cid}: PASS sem evidência')
        if requirement == 'O':
            if status == 'FAIL': blockers.append(f'{cid}: obrigatório em FAIL')
            elif status == 'NÃO VERIFICADO': pending.append(f'{cid}: obrigatório não verificado')
        elif status == 'FAIL':
            failed_recommended.add(cid)
    covered_failures, seen = set(), set()
    for item in findings:
        if not isinstance(item, dict): raise ValueError('Achado inválido')
        fid, priority, confidence, state = (item.get(k) for k in ('id','prioridade','confianca','estado'))
        if not isinstance(fid, str) or not re.fullmatch(r'SEC-\d+', fid) or fid in seen:
            raise ValueError('ID de achado inválido ou duplicado')
        seen.add(fid)
        if priority not in ('P0','P1','P2','P3','INFO') or confidence not in ('confirmada','provável','potencial') or state not in ('aberto','aguardando reteste','corrigido e retestado','falso positivo justificado'):
            raise ValueError(f'{fid}: classificação inválida')
        related = item.get('controles', [])
        if not isinstance(related,list) or any(not isinstance(c,str) or c not in rules for c in related):
            raise ValueError(f'{fid}: controles inválidos')
        if not nonempty(item.get('evidencia')):
            pending.append(f'{fid}: evidência ausente')
        if state in ('corrigido e retestado','falso positivo justificado'):
            field = 'reteste' if state == 'corrigido e retestado' else 'justificativa'
            if nonempty(item.get(field)) and nonempty(item.get('evidencia')):
                continue
            pending.append(f'{fid}: fechamento sem prova'); state = 'aguardando reteste'
        if priority != 'INFO' and nonempty(item.get('evidencia')):
            covered_failures.update(related)
        if priority in ('P0','P1'):
            (pending if confidence == 'potencial' else blockers).append(f'{fid}: {priority} {state}')
        elif priority in ('P2','P3'):
            ex = item.get('excecao')
            fields = ('responsavel','justificativa','mitigacao','evidencia_mitigacao','aprovador','registro_aprovacao')
            try:
                valid = isinstance(ex,dict) and all(nonempty(ex.get(k)) for k in fields) and date(ex.get('validade')) > today and today <= date(ex.get('prazo')) <= date(ex.get('validade'))
            except ValueError:
                valid = False
            if not valid: pending.append(f'{fid}: exceção P2/P3 ausente, vencida ou incompleta')
    for cid in sorted(failed_recommended - covered_failures):
        pending.append(f'{cid}: FAIL sem triagem vinculada')
    approval = report.get('aprovacao')
    if not isinstance(approval,dict) or not all(nonempty(approval.get(k)) for k in ('responsavel','registro','revisao_independente')) or approval.get('commit') != report.get('commit') or approval.get('ambiente') != report.get('ambiente'):
        pending.append('Aprovação humana/revisão independente vinculada ao commit e ambiente ausente')
    decision = 'NO-GO' if blockers else 'PENDENTE' if pending else 'GO'
    return {'decisao':decision, 'bloqueadores':blockers,'pendencias':pending, 'limite':'Consistência declaratória, não verificação independente de evidências.'}

def unique_keys(pairs):
    obj = {}
    for k,v in pairs:
        if k in obj: raise ValueError(f'Chave JSON duplicada: {k}')
        obj[k] = v
    return obj

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('relatorio',type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.relatorio.read_text(encoding='utf-8'), object_pairs_hook=unique_keys)
        result = evaluate(data)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return {'GO':0,'PENDENTE':2,'NO-GO':3}[result['decisao']]
    except (ValueError, OSError, TypeError) as e:
        print(json.dumps({'decisao':'PENDENTE','erro':str(e)},ensure_ascii=False))
        return 2
if __name__ == '__main__':
    raise SystemExit(main())
