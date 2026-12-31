"""Verify packaged bytes without launching the application."""
from pathlib import Path
import hashlib
import json
import os
import re
import sys
import platform
from importlib.metadata import version

from PyInstaller.archive.readers import CArchiveReader

# CPython 3.13.17 PCbuild/get_externals.bat and matching official NuGet binary.
FFI = {'eff52743773eb550fcc6ce3efc37c85724502233b6b002a35496d828bd7b280a': '3.4.4'}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def manifest(entries, components):
    files = {}
    for c in components:
        if c['type'] != 'file':
            continue
        name = c['name']
        if name in files:
            raise ValueError(f'Duplicate SBOM file {name}')
        files[name] = next(h['content'] for h in c['hashes'] if h['alg'] == 'SHA-256')
        if files[name] != entries.get(name):
            raise ValueError(f'Archive differs from SBOM for {name}')
    missing = [k for k in entries if k.lower().endswith(('.dll', '.pyd')) and k not in files]
    if missing:
        raise ValueError(f'Unlisted native files {missing}')
    return files


def verify(exe, components):
    archive = CArchiveReader(str(exe))
    entries = {}
    for key in archive.toc:
        name = key.replace(chr(92), '/')
        if name in entries:
            raise ValueError(f'Ambiguous packaged path {name}')
        if name.lower().endswith(('.dll', '.pyd')) or any(
                c['type'] == 'file' and c['name'] == name for c in components):
            entries[name] = sha(archive.extract(key))
    return manifest(entries, components)


def build_record(root, exe, components, digest):
    if sha(exe.read_bytes()) != digest:
        raise ValueError("Executable digest mismatch")
    files = verify(exe, components)
    from native_deps import BASE, SQL_URL, ZIP_SHA3, DLLS, SQLITE, OPENSSL
    for name, expected in DLLS.items():
        if files.get(name) != expected:
            raise ValueError(f'Native archive digest mismatch for {name}')
    for name in ('libffi-8.dll',):
        if files[name] != sha((Path(sys.base_prefix) / 'DLLs' / name).read_bytes()):
            raise ValueError(f'Unexpected Python runtime library {name}')
    dom = 'webview/js/lib/dom_json.js'
    import importlib.util
    path = Path(importlib.util.find_spec('webview').origin).parent / 'js/lib/dom_json.js'
    raw = path.read_bytes()
    match = re.search(rb'@version\s+([0-9.]+)', raw)
    if sha(raw) != files[dom] or not match:
        raise ValueError('Cannot verify domJSON')
    if files['libffi-8.dll'] not in FFI:
        raise ValueError('Review libffi version and upstream hash before packaging')
    for item in components:
        if item['name'] == 'domJSON':
            item['version'] = match[1].decode('ascii')
        if item['name'] == 'libffi':
            item['version'] = FFI[files['libffi-8.dll']]
    record = dict(executable=exe.name, sha256=digest, python=platform.python_version(),
                  pyinstaller=version('pyinstaller'), requirements_sha256=sha((root/'requirements.txt').read_bytes()),
                  files=files, native_sources={'OpenSSL': [OPENSSL, BASE], 'SQLite': [SQLITE, SQL_URL, ZIP_SHA3]},
                  github={k: os.environ.get('GITHUB_'+k) for k in
                                      ('REPOSITORY','SHA','RUN_ID','RUN_ATTEMPT','WORKFLOW_REF')})
    return record


def write_record(root, exe, components, digest):
    record = build_record(root, exe, components, digest)
    (exe.parent/'BUILD-INFO.json').write_text(json.dumps(record, indent=2), encoding='utf8')
