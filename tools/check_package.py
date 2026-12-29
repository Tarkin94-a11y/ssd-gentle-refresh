"""Verify module independence and optionally probe a trusted local preview EXE."""
import builtins
from pathlib import Path
import shutil
import subprocess
import sys
import symtable
import tempfile
import uuid

from assemble import ROOT, UNITS, render_ui


def referenced_globals(scope):
    names = {s.get_name() for s in scope.get_symbols() if s.is_global() and s.is_referenced()}
    for child in scope.get_children():
        names.update(referenced_globals(child))
    return names


def check_bindings():
    """Find missing module imports even in code paths skipped on this machine."""
    for unit in UNITS:
        path = ROOT / 'app' / (unit + '.py')
        table = symtable.symtable(path.read_text('utf8'), str(path), 'exec')
        bound = {s.get_name() for s in table.get_symbols() if s.is_local()}
        unknown = referenced_globals(table) - bound - set(vars(builtins)) - {'__file__'}
        if unknown:
            raise RuntimeError(f'{unit} references undefined globals {sorted(unknown)}')


def check_imports():
    check_bindings()
    for unit in UNITS:
        module = 'app.' + unit.replace('/', '.')
        subprocess.run([sys.executable, '-c', 'import ' + module],
                       cwd=ROOT, timeout=30, check=True)
    print(f'{len(UNITS)} independent imports passed')


def check_preview(binary):
    from PyInstaller.archive.readers import CArchiveReader

    sys.path.insert(0, str(ROOT))
    from app.updater.install import STABLE_EXE, UPDATE_TAG, _launch_checked

    archive = CArchiveReader(str(binary)).open_embedded_archive('PYZ.pyz')
    for unit in UNITS:
        if 'app.' + unit.replace('/', '.') not in archive.toc:
            raise RuntimeError(f'Missing module {unit}')
    if render_ui() not in archive.extract('sgr_embedded_ui').co_consts:
        raise RuntimeError('Embedded UI differs from source')
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder).resolve()
        exe = root / STABLE_EXE
        shutil.copyfile(binary, exe)
        stage = root / ('sgr20.update-' + uuid.uuid4().hex)
        stage.mkdir()
        if not _launch_checked(exe, stage, UPDATE_TAG, restart=False):
            raise RuntimeError('Hidden startup probe failed')
    print(f'{UPDATE_TAG} modules, embedded UI and hidden startup passed')


if __name__ == '__main__':
    check_imports()
    if len(sys.argv) == 2:
        check_preview(Path(sys.argv[1]).resolve(strict=True))
