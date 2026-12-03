"""Casos sintéticos em repositório Git temporário. Sem rede, banco ou credenciais."""
import datetime as dt
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

BASE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('gate', BASE / 'scripts/check-gate.py')
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
TODAY = dt.date(2026, 12, 2)
FILE = {'tipo': 'arquivo', 'caminho': 'src/app.js', 'linha': 1, 'trecho': 'exigirSessao()'}
RUN = {'tipo': 'comando', 'comando': 'npm test', 'exit_code': 0, 'resultado': '12 casos, 12 aprovados'}
NONE = {'tipo': 'busca', 'padrao': 'graphql', 'ocorrencias': 0}


def git(root, *args):
    subprocess.run(['git', '-C', str(root), '-c', 'user.name=T', '-c', 'user.email=t@example.invalid', '-c', 'commit.gpgsign=false', *args], check=True, capture_output=True)


class GateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name) / 'projeto'
        (cls.root / 'src').mkdir(parents=True)
        (cls.root / 'src/app.js').write_text('exigirSessao();\nconceder(cargo);\nconceder(outro);\n', encoding='utf-8')
        (cls.root / 'src/pagamento.js').write_text('export const webhook = 1;\n', encoding='utf-8')
        (cls.root / '.env').write_text('SEGREDO=ficticio\n', encoding='utf-8')
        git(cls.root, 'init', '-b', 'main')
        git(cls.root, 'add', '-A', '-f')
        git(cls.root, 'commit', '-m', 'x')
        cls.repo = gate.Repo(cls.root)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def report(self, classe='M+S'):
        return {'esquema': '1.3', 'classe': classe, 'commit': self.repo.head, 'ambiente': 'sintetico', 'escopo': 'fixture', 'integral': True,
                'controles': {c: {'resultado': 'PASS', 'evidencia': [dict(FILE), dict(RUN)]} for c in gate.matrix()}, 'achados': [],
                'aprovacao': {'responsavel': 'Pessoa fictícia', 'registro': 'fixture', 'revisao_independente': 'fixture', 'commit': self.repo.head, 'ambiente': 'sintetico'}}

    def finding(self, priority='P2', confidence='confirmada', state='aberto'):
        return {'id': 'SEC-001', 'prioridade': priority, 'confianca': confidence, 'estado': state, 'evidencia': [dict(FILE)], 'controles': ['C09'],
                'equivalentes': {'padrao': r'conceder\(', 'ocorrencias': 2, 'classificacao': '2 com o mesmo defeito'}}

    def exception(self):
        return {'responsavel': 'A', 'justificativa': 'b', 'mitigacao': 'c', 'evidencia_mitigacao': 'd', 'aprovador': 'E', 'registro_aprovacao': 'f', 'prazo': '2026-12-10', 'validade': '2026-12-15'}

    def check(self, report, expected, text=None, repo='padrao'):
        result = gate.evaluate(report, self.repo if repo == 'padrao' else repo, TODAY)
        self.assertEqual(result['decisao'], expected, result)
        if text:
            self.assertIn(text, ' | '.join(result['pendencias'] + result['bloqueadores']))
        return result

    def with_control(self, cid, item, expected, text=None, classe='M+S'):
        report = self.report(classe)
        report['controles'][cid] = item
        return self.check(report, expected, text)

    def with_finding(self, item, expected, text=None):
        report = self.report()
        report['achados'] = [item]
        return self.check(report, expected, text)

    # Relatório completo e os dois furos da v1.2.1
    def test_go(self):
        self.assertTrue(self.check(self.report(), 'GO')['nao_conferidas'])

    def test_all_na_is_not_go(self):
        report = self.report()
        report['controles'] = {c: {'resultado': 'N/A', 'justificativa': 'não se aplica aqui', 'evidencia': [dict(NONE)]} for c in gate.matrix()}
        self.check(report, 'PENDENTE', 'C07: não admite N/A')

    def test_generic_text_is_not_go(self):
        for value in ('ok', ['tudo certo'], [{'tipo': 'texto', 'valor': 'ok'}], [], None):
            with self.subTest(value=value):
                self.with_control('C01', {'resultado': 'PASS', 'evidencia': value}, 'PENDENTE', 'C01')

    def test_without_root_is_never_go(self):
        self.check(self.report(), 'PENDENTE', '--raiz', repo=None)

    # Evidência conferida no repositório
    def test_file_evidence_is_reopened(self):
        for change, text in (({'caminho': 'src/nao.js'}, 'não está entre'), ({'linha': 2}, 'não contém'), ({'linha': 99}, 'não contém'),
                             ({'caminho': '../fora.js'}, 'não está entre'), ({'caminho': '.env', 'trecho': 'SEGREDO'}, 'não está entre'), ({'linha': True}, 'exige')):
            with self.subTest(change=change):
                self.with_control('C01', {'resultado': 'PASS', 'evidencia': [{**FILE, **change}]}, 'PENDENTE', text)

    def test_search_is_repeated(self):
        self.with_control('C23', {'resultado': 'N/A', 'justificativa': 'sem criptografia', 'evidencia': [{'tipo': 'busca', 'padrao': 'conceder', 'ocorrencias': 0}]}, 'PENDENTE', 'o repositório tem 2')

    def test_search_must_reach_files(self):
        item = {'resultado': 'N/A', 'justificativa': 'sem criptografia', 'evidencia': [{**NONE, 'caminhos': ['naoexiste/*']}]}
        self.with_control('C23', item, 'PENDENTE', 'não alcança')

    def test_invalid_regex(self):
        self.with_control('C23', {'resultado': 'N/A', 'justificativa': 'sem criptografia', 'evidencia': [{**NONE, 'padrao': 'abc('}]}, 'PENDENTE', 'inválido')

    def test_na_documented(self):
        self.with_control('C23', {'resultado': 'N/A', 'justificativa': 'sem criptografia', 'evidencia': [dict(NONE)]}, 'GO')

    def test_na_contradicted_by_code(self):
        item = {'resultado': 'N/A', 'justificativa': 'não há webhook', 'evidencia': [dict(NONE)]}
        self.with_control('C12', item, 'PENDENTE', 'contrariado')
        self.with_control('C12', {**item, 'sinais_descartados': 'nome de constante, sem rota'}, 'GO')

    def test_na_without_reason(self):
        self.with_control('C23', {'resultado': 'N/A', 'evidencia': [dict(NONE)]}, 'PENDENTE', 'sem justificativa')

    def test_tests_require_command(self):
        self.with_control('C05', {'resultado': 'PASS', 'evidencia': [dict(FILE)]}, 'PENDENTE', 'exige teste')

    def test_failed_command_is_not_evidence(self):
        self.with_control('C16', {'resultado': 'PASS', 'evidencia': [{**RUN, 'exit_code': 1}]}, 'PENDENTE', 'diferente')
        self.with_control('C16', {'resultado': 'PASS', 'evidencia': [{**RUN, 'exit_code': 1, 'exit_esperado': 1}]}, 'GO')

    def test_record_only_where_accepted(self):
        record = {'tipo': 'registro', 'origem': 'painel do provedor', 'data': '2026-12-01', 'descricao': 'MFA exigido'}
        self.with_control('C14', {'resultado': 'PASS', 'evidencia': [record]}, 'GO')
        self.with_control('C09', {'resultado': 'PASS', 'evidencia': [record]}, 'PENDENTE', 'sozinho')

    def test_commit_and_clean_tree(self):
        report = self.report()
        report['commit'] = report['aprovacao']['commit'] = 'a' * 40
        self.check(report, 'PENDENTE', 'commit atual')
        extra = self.root / 'novo.txt'
        extra.write_text('x', encoding='utf-8')
        try:
            self.check(self.report(), 'PENDENTE', 'modificados', repo=gate.Repo(self.root))
        finally:
            extra.unlink()

    # Pendências tipadas
    def test_unverified_needs_type(self):
        self.with_control('C18', {'resultado': 'NÃO VERIFICADO'}, 'PENDENTE', 'sem tipo')
        item = {'resultado': 'NÃO VERIFICADO', 'pendencia': {'tipo': 'REGISTRO', 'motivo': 'sem acesso ao registro', 'falta': 'data da restauração'}}
        self.assertEqual(self.with_control('C18', item, 'PENDENTE', 'obrigatório não verificado')['falta_por_tipo'], {'REGISTRO': ['C18: data da restauração']})
        item['pendencia']['tipo'] = 'LOCAL'
        self.with_control('C18', item, 'PENDENTE', 'local não concluída')

    def test_recommended_unverified_with_type_does_not_block(self):
        item = {'resultado': 'NÃO VERIFICADO', 'pendencia': {'tipo': 'AMBIENTE', 'motivo': 'sem acesso ao painel', 'falta': 'conferir MFA no painel'}}
        self.with_control('C14', item, 'GO', classe='A')

    # Regras herdadas
    def test_tenant_failure(self):
        self.with_control('C07', {'resultado': 'FAIL', 'evidencia': [dict(FILE)]}, 'NO-GO')

    def test_missing_control(self):
        report = self.report()
        del report['controles']['C21']
        self.check(report, 'PENDENTE', 'cobertura ausente')

    def test_findings_block(self):
        self.with_finding(self.finding('P0'), 'NO-GO')
        self.with_finding(self.finding('P1', 'provável'), 'NO-GO')
        self.with_finding(self.finding('P1', 'potencial'), 'PENDENTE')
        self.with_finding(self.finding('P1', state='aguardando reteste'), 'NO-GO')

    def test_retest_needs_command(self):
        item = self.finding('P1', state='corrigido e retestado')
        self.with_finding(item, 'NO-GO', 'reteste exige')
        self.with_finding({**item, 'reteste': 'testei e passou'}, 'NO-GO')
        self.with_finding({**item, 'reteste': [dict(RUN)]}, 'GO')

    def test_false_positive(self):
        item = self.finding('P1', state='falso positivo justificado')
        self.with_finding(item, 'NO-GO')
        self.with_finding({**item, 'justificativa': 'constante do código'}, 'GO')

    def test_equivalents_required(self):
        item = {**self.finding(), 'excecao': self.exception()}
        self.with_finding(item, 'GO')
        self.with_finding({k: v for k, v in item.items() if k != 'equivalentes'}, 'PENDENTE', 'equivalentes')
        self.with_finding({**item, 'equivalentes': {**item['equivalentes'], 'ocorrencias': 1}}, 'PENDENTE', 'o repositório tem 2')

    def test_exceptions(self):
        self.with_finding(self.finding(), 'PENDENTE', 'exceção')
        self.with_finding({**self.finding(), 'excecao': {**self.exception(), 'validade': '2026-12-01'}}, 'PENDENTE', 'exceção')
        self.with_finding({**self.finding('P1'), 'excecao': self.exception()}, 'NO-GO')
        report = self.report()
        report['achados'] = [{**self.finding(), 'excecao': self.exception()}]
        report['controles']['C09'] = {'resultado': 'FAIL', 'evidencia': [dict(FILE)]}
        self.check(report, 'NO-GO')

    def test_approval(self):
        report = self.report()
        del report['aprovacao']
        self.check(report, 'PENDENTE', 'Aprovação')
        report = self.report()
        report['aprovacao']['commit'] = 'outro'
        self.check(report, 'PENDENTE', 'Aprovação')

    def test_partial(self):
        report = self.report()
        report['integral'] = False
        self.check(report, 'PENDENTE', 'integral')

    def test_recommended_fail_untriaged(self):
        self.with_control('C26', {'resultado': 'FAIL', 'evidencia': [dict(FILE)]}, 'PENDENTE', 'triagem', classe='E')

    def test_invalid_reports(self):
        for change in ({'esquema': '1.2'}, {'classe': 'X'}, {'controles': []}, {'controles': {'C99': {}}}, {'achados': [self.finding(), self.finding()]}):
            with self.subTest(change=list(change)):
                self.assertRaises(ValueError, gate.evaluate, {**self.report(), **change}, self.repo, TODAY)
        self.with_control_raises({'resultado': 'OK'})
        self.assertRaises(ValueError, gate.unique_keys, [('x', 1), ('x', 2)])

    def with_control_raises(self, item):
        report = self.report()
        report['controles']['C01'] = item
        self.assertRaises(ValueError, gate.evaluate, report, self.repo, TODAY)

    def test_cli(self):
        def run(data, *extra):
            path = Path(self.tmp.name) / 'relatorio.json'
            path.write_text(json.dumps(data), encoding='utf-8')
            return subprocess.run([sys.executable, str(BASE / 'scripts/check-gate.py'), str(path), *extra], capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(run(self.report(), '--raiz', str(self.root)).returncode, 0)
        self.assertEqual(run(self.report()).returncode, 2)
        self.assertEqual(run(self.report(), '--raiz', self.tmp.name).returncode, 2)
        sample = json.loads((BASE / 'templates/gate-report.json').read_text(encoding='utf-8'))
        done = run(sample, '--raiz', str(self.root))
        self.assertEqual(done.returncode, 2)
        self.assertNotIn('erro', json.loads(done.stdout))


if __name__ == '__main__':
    unittest.main()
