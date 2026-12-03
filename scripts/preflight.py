#!/usr/bin/env python3
"""Confere o ambiente antes da auditoria. Só lê arquivos: não executa código do projeto,
não usa rede, não abre .env* e nunca mostra valores de variáveis.

Saída: 0 sem divergência detectada (leia "situacao": pode não ter sido conferido),
1 instalação diverge do lockfile, 2 erro de uso.

npm: compara a versão de cada pacote instalado com o lockfile. pnpm: compara apenas o
lockfile do projeto com o lockfile gravado na instalação, sem abrir os pacotes."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

SKIP = {'.git', 'node_modules', '.next', 'dist', 'build', 'coverage', '.venv', 'venv', '__pycache__', '.claude', '.agents', '.codex'}
CODE = {'.js', '.mjs', '.cjs', '.jsx', '.ts', '.mts', '.cts', '.tsx', '.py', '.rb', '.go', '.php', '.java', '.kt', '.rs', '.cs', '.sh', '.yml', '.yaml', '.toml'}
SYSTEM = {'PATH', 'PATHEXT', 'HOME', 'HOMEPATH', 'HOMEDRIVE', 'USER', 'USERNAME', 'USERPROFILE', 'SHELL', 'LANG', 'TERM', 'TEMP', 'TMP', 'PWD', 'OLDPWD', 'OS', 'COMSPEC', 'WINDIR', 'SYSTEMROOT', 'APPDATA', 'LOCALAPPDATA', 'PROGRAMFILES', 'PROGRAMDATA', 'HOSTNAME', 'COMPUTERNAME', 'SHLVL', 'EDITOR', 'DISPLAY'}
TOOLS = ('gitleaks', 'semgrep', 'osv-scanner', 'trivy', 'pip-audit', 'node', 'npm', 'pnpm', 'yarn', 'docker', 'psql')
MAX_BYTES = 500_000
MAX_DIFFS = 50


def load(path):
    try:
        data = json.loads(path.read_text(encoding='utf-8-sig'))
        return data if isinstance(data, dict) else None
    except (OSError, ValueError, RecursionError):
        return None


def section(data, key):
    value = (data or {}).get(key)
    return value if isinstance(value, dict) else {}


def git(root, *args):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith('GIT_')}
    command = ['git', '--no-optional-locks', '-c', 'core.fsmonitor=false', '-c', f'core.hooksPath={os.devnull}', '-C', str(root), *args]
    try:
        done = subprocess.run(command, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=30, env=env)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def lock_drift(root):
    """Compara o lockfile com o instalado. Devolve (gerenciador, situação, diferenças)."""
    npm_lock = next((root / n for n in ('npm-shrinkwrap.json', 'package-lock.json') if (root / n).is_file()), None)
    if npm_lock:
        lock = load(npm_lock)
        if not lock or not isinstance(lock.get('packages'), dict):
            return 'npm', 'lockfile não reconhecido (exige lockfileVersion 2 ou 3)', []
        if not (root / 'node_modules').is_dir():
            return 'npm', 'dependências não instaladas', []
        diffs = []
        for rel, item in lock['packages'].items():
            # Inclui transitivas aninhadas e node_modules dentro de workspaces.
            if 'node_modules/' not in rel or not isinstance(item, dict) or item.get('link') or not re.fullmatch(r'[\w@./+~-]+', rel) or '..' in rel.split('/') or rel.startswith('/'):
                continue
            name = rel[13:] if rel.startswith('node_modules/') else rel
            wanted = item.get('version')
            manifest = load(root / rel / 'package.json')
            if manifest is None:
                if not item.get('optional') and not item.get('peer') and not item.get('devOptional'):
                    diffs.append(f'{name}: lockfile {str(wanted)[:40]}, ausente')
            elif wanted and manifest.get('version') != wanted:
                diffs.append(f"{name}: lockfile {str(wanted)[:40]}, instalado {str(manifest.get('version'))[:40]}")
        return 'npm', 'diverge' if diffs else 'confere', diffs
    if (root / 'pnpm-lock.yaml').is_file():
        installed = root / 'node_modules/.pnpm/lock.yaml'
        if not installed.is_file():
            return 'pnpm', 'dependências não instaladas', []
        same = installed.read_bytes().replace(b'\r\n', b'\n') == (root / 'pnpm-lock.yaml').read_bytes().replace(b'\r\n', b'\n')
        return 'pnpm', 'lockfiles iguais (pacotes instalados não conferidos)' if same else 'pode divergir', [] if same else ['o lockfile da instalação é diferente do lockfile do projeto']
    for name in ('yarn.lock', 'bun.lock', 'bun.lockb', 'poetry.lock', 'uv.lock', 'Pipfile.lock', 'requirements.txt', 'Cargo.lock', 'go.sum', 'composer.lock', 'Gemfile.lock'):
        if (root / name).is_file():
            return name, 'não conferido por este script', []
    return None, 'sem lockfile reconhecido', []


def sources(root):
    for folder, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP]
        for name in files:
            if Path(name).suffix in CODE and not name.startswith('.env'):
                yield Path(folder) / name
    manifest = load(root / 'package.json')
    for group in ('dependencies', 'devDependencies'):
        for dep in section(manifest, group):
            if not re.fullmatch(r'(@[\w.-]+/)?\w[\w.-]*', dep):
                continue
            base = root / 'node_modules' / dep
            if not base.is_dir():
                continue
            for path in sorted(base.glob('*.*js'))[:20]:
                yield path


def env_in_use(root, environ):
    names = {n for n in environ if re.fullmatch(r'[A-Z][A-Z0-9_]{2,}', n) and n not in SYSTEM}
    found = {}
    for path in sources(root):
        try:
            if path.is_symlink() or path.stat().st_size > MAX_BYTES:
                continue
            text = path.read_text(encoding='utf-8', errors='ignore')
        except OSError:
            continue
        for name in set(re.findall(r'\b[A-Z][A-Z0-9_]{2,}\b', text)) & names:
            found.setdefault(name, path.relative_to(root).as_posix())
    return dict(sorted(found.items()))


def inspect(root, environ=None):
    environ = os.environ if environ is None else environ
    manager, state, diffs = lock_drift(root)
    shown = diffs[:MAX_DIFFS] + ([f'... e mais {len(diffs) - MAX_DIFFS}'] if len(diffs) > MAX_DIFFS else [])
    dirty = git(root, 'status', '--porcelain')
    return {
        'commit': git(root, 'rev-parse', 'HEAD'),
        'arquivos_modificados': None if dirty is None else len(dirty.splitlines()),
        'dependencias': {'origem': manager, 'situacao': state, 'diferencas': shown},
        'variaveis_do_terminal_citadas': env_in_use(root, environ),
        'scripts_para_ler': sorted(section(load(root / 'package.json'), 'scripts')),
        'ferramentas_no_path': [t for t in TOOLS if shutil.which(t)],
    }


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('raiz', type=Path)
    root = parser.parse_args().raiz.resolve()
    if not root.is_dir():
        print('Raiz inexistente', file=sys.stderr)
        return 2
    result = inspect(root)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result['dependencias']['situacao'] in ('diverge', 'pode divergir') else 0


if __name__ == '__main__':
    raise SystemExit(main())
