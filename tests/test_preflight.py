"""Projetos sintéticos em pasta temporária. Sem rede e sem execução de código do projeto."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/preflight.py'
spec = importlib.util.spec_from_file_location('preflight', SCRIPT)
preflight = importlib.util.module_from_spec(spec)
spec.loader.exec_module(preflight)


class PreflightTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.write('package.json', {'scripts': {'test': 'node --test'}, 'dependencies': {'mini-log': '1.4.0'}})
        self.write('package-lock.json', {'packages': {'': {}, 'node_modules/mini-log': {'version': '1.4.0'}, 'node_modules/so-linux': {'version': '1.0.0', 'optional': True}}})

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, data):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data if isinstance(data, str) else json.dumps(data), encoding='utf-8')

    def state(self):
        return preflight.inspect(self.root, {})['dependencias']

    def test_npm(self):
        self.assertEqual(self.state()['situacao'], 'dependências não instaladas')
        self.write('node_modules/mini-log/package.json', {'version': '2.0.1'})
        self.assertEqual(self.state()['diferencas'], ['mini-log: lockfile 1.4.0, instalado 2.0.1'])
        self.write('node_modules/mini-log/package.json', {'version': '1.4.0'})
        self.assertEqual(self.state()['situacao'], 'confere')

    def test_npm_missing_package(self):
        (self.root / 'node_modules').mkdir()
        self.assertEqual(self.state()['diferencas'], ['mini-log: lockfile 1.4.0, ausente'])

    def test_pnpm(self):
        (self.root / 'package-lock.json').unlink()
        self.write('pnpm-lock.yaml', 'a: 1\n')
        self.write('node_modules/.pnpm/lock.yaml', 'a: 2\n')
        self.assertEqual(self.state()['situacao'], 'pode divergir')
        self.write('node_modules/.pnpm/lock.yaml', 'a: 1\n')
        self.assertIn('pacotes instalados não conferidos', self.state()['situacao'])

    def test_environment_names_only(self):
        self.write('src/a.js', 'process.env.LOG_FORMAT')
        self.write('node_modules/mini-log/index.js', 'env.LOG_LEVEL')
        self.write('.env', 'SOMENTE_NO_ENV=x')
        result = preflight.inspect(self.root, {'LOG_FORMAT': 'VALOR-SECRETO', 'LOG_LEVEL': 'VALOR-SECRETO', 'SOMENTE_NO_ENV': 'x', 'NAO_USADA': 'x', 'PATH': 'x'})
        self.assertEqual(result['variaveis_do_terminal_citadas'], {'LOG_FORMAT': 'src/a.js', 'LOG_LEVEL': 'node_modules/mini-log/index.js'})
        self.assertNotIn('VALOR-SECRETO', json.dumps(result))

    def test_broken_files_do_not_crash(self):
        self.write('package.json', '{')
        self.write('package-lock.json', '[]')
        self.assertIn('não reconhecido', self.state()['situacao'])
        self.write('package-lock.json', '[' * 100_000)
        self.assertIn('não reconhecido', self.state()['situacao'])
        self.write('package-lock.json', {'lockfileVersion': 1, 'dependencies': {}})
        self.assertIn('não reconhecido', self.state()['situacao'])
        self.write('package.json', {'dependencies': [1, None], 'scripts': 'x'})
        self.assertEqual(preflight.inspect(self.root, {})['scripts_para_ler'], [])

    def test_transitive_and_workspaces(self):
        self.write('package-lock.json', {'packages': {
            'node_modules/a/node_modules/b': {'version': '1.0.0'},
            'packages/app': {'version': '9.9.9'},
            'node_modules/app': {'resolved': 'packages/app', 'link': True},
            'packages/app/node_modules/c': {'version': '1.0.0'},
            'node_modules/../../fora': {'version': '1.0.0'}}})
        for rel in ('node_modules/a/node_modules/b', 'packages/app/node_modules/c'):
            self.write(f'{rel}/package.json', {'version': '2.0.0'})
        self.assertEqual(self.state()['diferencas'], ['a/node_modules/b: lockfile 1.0.0, instalado 2.0.0', 'packages/app/node_modules/c: lockfile 1.0.0, instalado 2.0.0'])

    def test_shrinkwrap_and_missing_lockfile(self):
        self.write('npm-shrinkwrap.json', {'packages': {'node_modules/mini-log': {'version': '3.0.0'}}})
        self.write('node_modules/mini-log/package.json', {'version': '1.4.0'})
        self.assertEqual(self.state()['diferencas'], ['mini-log: lockfile 3.0.0, instalado 1.4.0'])
        for name in ('npm-shrinkwrap.json', 'package-lock.json'):
            (self.root / name).unlink()
        self.assertEqual(self.state()['situacao'], 'sem lockfile reconhecido')

    def test_dependency_name_cannot_leave_the_project(self):
        self.write('package.json', {'dependencies': {'../../fora': '1', 'C:/fora': '1', '/fora': '1'}})
        self.assertNotIn('fora', str([p for p in preflight.sources(self.root)]))

    def test_cli_exit_codes(self):
        run = lambda path: subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(run(self.root).returncode, 0)
        self.write('node_modules/mini-log/package.json', {'version': '2.0.1'})
        done = run(self.root)
        self.assertEqual(done.returncode, 1)
        self.assertEqual(json.loads(done.stdout)['scripts_para_ler'], ['test'])
        self.assertEqual(run(self.root / 'inexistente').returncode, 2)


if __name__ == '__main__':
    unittest.main()
