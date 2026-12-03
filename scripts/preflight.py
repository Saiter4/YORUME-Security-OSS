#!/usr/bin/env python3
"""Confere o ambiente antes da auditoria. Só lê arquivos: não executa código do projeto,
não usa rede, não abre .env* e nunca mostra valores de variáveis."""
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


def load(path):
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


def git(root, *args):
    try:
        done = subprocess.run(['git', '-c', 'core.fsmonitor=false', '-C', str(root), *args], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def lock_drift(root):
    """Compara o lockfile com o instalado. Devolve (gerenciador, situação, diferenças)."""
    if (root / 'package-lock.json').is_file():
        lock = load(root / 'package-lock.json')
        if not lock or not isinstance(lock.get('packages'), dict):
            return 'npm', 'lockfile não reconhecido', []
        if not (root / 'node_modules').is_dir():
            return 'npm', 'dependências não instaladas', []
        diffs = []
        for rel, item in lock['packages'].items():
            if not rel.startswith('node_modules/') or not isinstance(item, dict) or item.get('link') or '..' in rel.split('/'):
                continue
            wanted = item.get('version')
            manifest = load(root / rel / 'package.json')
            if manifest is None:
                if not item.get('optional') and not item.get('peer') and not item.get('devOptional'):
                    diffs.append(f'{rel[13:]}: lockfile {wanted}, ausente')
            elif wanted and manifest.get('version') != wanted:
                diffs.append(f"{rel[13:]}: lockfile {wanted}, instalado {manifest.get('version')}")
        return 'npm', 'diverge' if diffs else 'confere', diffs
    if (root / 'pnpm-lock.yaml').is_file():
        installed = root / 'node_modules/.pnpm/lock.yaml'
        if not installed.is_file():
            return 'pnpm', 'dependências não instaladas', []
        same = installed.read_bytes().replace(b'\r\n', b'\n') == (root / 'pnpm-lock.yaml').read_bytes().replace(b'\r\n', b'\n')
        return 'pnpm', 'confere' if same else 'pode divergir', [] if same else ['o lockfile da instalação é diferente do lockfile do projeto']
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
    manifest = load(root / 'package.json') or {}
    for group in ('dependencies', 'devDependencies'):
        for dep in manifest.get(group) or {}:
            base = root / 'node_modules' / dep
            if '..' in dep or not base.is_dir():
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
    dirty = git(root, 'status', '--porcelain')
    return {
        'commit': git(root, 'rev-parse', 'HEAD'),
        'arquivos_modificados': None if dirty is None else len(dirty.splitlines()),
        'dependencias': {'origem': manager, 'situacao': state, 'diferencas': diffs},
        'variaveis_do_terminal_citadas': env_in_use(root, environ),
        'scripts_para_ler': (load(root / 'package.json') or {}).get('scripts') or {},
        'ferramentas_no_path': [t for t in TOOLS if shutil.which(t)],
    }


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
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
