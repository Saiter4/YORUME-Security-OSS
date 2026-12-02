"""Casos sintéticos: não envolvem rede, banco nem credenciais."""
import copy
import datetime as dt
import importlib.util
from pathlib import Path
import unittest
spec = importlib.util.spec_from_file_location('gate', Path(__file__).resolve().parents[1]/'scripts/check-gate.py')
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
TODAY = dt.date(2026,12,2)

def report():
    return {'classe':'M+S','commit':'fixture-abc','ambiente':'staging-sintetico','escopo':'fixture', 'integral':True,
            'controles':{cid:{'resultado':'PASS','evidencia':'fixture: teste passou'} for cid in gate.matrix()},
            'achados':[], 'aprovacao':{'responsavel':'Pessoa fictícia','registro':'fixture de aprovação','revisao_independente':'fixture revisão','commit':'fixture-abc','ambiente':'staging-sintetico'}}

def finding(priority='P2',confidence='confirmada',state='aberto'):
    return {'id':'SEC-001','prioridade':priority,'confianca':confidence,'estado':state,'evidencia':'fixture de evidência','controles':['C09']}

def exception():
    return {'responsavel':'Pessoa fictícia','justificativa':'fixture','mitigacao':'controle compensatório','evidencia_mitigacao':'fixture de teste','aprovador':'Pessoa fictícia 2','registro_aprovacao':'fixture','prazo':'2026-12-10','validade':'2026-12-15'}

class GateTests(unittest.TestCase):
    def check(self,r,expected): self.assertEqual(gate.evaluate(r,TODAY)['decisao'],expected)
    def test_go(self): self.check(report(),'GO')
    def test_tenant_sensitive(self):
        r=report();r['controles']['C07']['resultado']='FAIL';self.check(r,'NO-GO')
    def test_missing_control(self):
        r=report();del r['controles']['C21'];self.check(r,'PENDENTE')
    def test_no_proof(self):
        r=report();r['controles']['C01']['evidencia']='';self.check(r,'PENDENTE')
    def test_na_without_reason(self):
        r=report();r['controles']['C08']['resultado']='N/A';self.check(r,'PENDENTE')
    def test_na_documented(self):
        r=report();r['controles']['C12']={'resultado':'N/A','justificativa':'sem webhook','evidencia':'fixture inventário'};self.check(r,'GO')
    def test_critical(self):
        r=report();r['achados']=[finding('P0')];self.check(r,'NO-GO')
    def test_high_potential(self):
        r=report();r['achados']=[finding('P1','potencial')];self.check(r,'PENDENTE')
    def test_high_awaiting_retest(self):
        r=report();r['achados']=[finding('P1',state='aguardando reteste')];self.check(r,'NO-GO')
    def test_high_claimed_fixed_without_proof(self):
        r=report();r['achados']=[finding('P1',state='corrigido e retestado')];self.check(r,'NO-GO')
    def test_high_fixed(self):
        r=report();f=finding('P1',state='corrigido e retestado');f['reteste']='fixture';r['achados']=[f];self.check(r,'GO')
    def test_exception_required(self):
        r=report();r['achados']=[finding()];self.check(r,'PENDENTE')
    def test_exception_valid(self):
        r=report();f=finding();f['excecao']=exception();r['achados']=[f];self.check(r,'GO')
    def test_exception_expired(self):
        r=report();f=finding();f['excecao']=exception();f['excecao']['validade']='2026-12-01';r['achados']=[f];self.check(r,'PENDENTE')
    def test_exception_cannot_override_fail(self):
        r=report();f=finding();f['excecao']=exception();r['achados']=[f];r['controles']['C09']['resultado']='FAIL';self.check(r,'NO-GO')
    def test_exception_cannot_override_p1(self):
        r=report();f=finding('P1');f['excecao']=exception();r['achados']=[f];self.check(r,'NO-GO')
    def test_no_human(self):
        r=report();del r['aprovacao'];self.check(r,'PENDENTE')
    def test_wrong_commit(self):
        r=report();r['aprovacao']['commit']='other';self.check(r,'PENDENTE')
    def test_partial(self):
        r=report();r['integral']=False;self.check(r,'PENDENTE')
    def test_unknown_status(self):
        r=report();r['controles']['C01']['resultado']='OK';self.assertRaises(ValueError,gate.evaluate,r,TODAY)
    def test_duplicate_findings(self):
        r=report();r['achados']=[finding(),finding()];self.assertRaises(ValueError,gate.evaluate,r,TODAY)
    def test_recommended_fail_untriaged(self):
        r=report();r['classe']='E';r['controles']['C26']['resultado']='FAIL';self.check(r,'PENDENTE')
    def test_duplicate_json(self): self.assertRaises(ValueError,gate.unique_keys,[('x',1),('x',2)])
if __name__ == '__main__': unittest.main()
