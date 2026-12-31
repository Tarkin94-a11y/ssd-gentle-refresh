"""Pinned Windows x64 dependencies for the frozen executable only."""
from pathlib import Path
try:
    from _sha2 import sha256  # Avoid loading the host OpenSSL before the runtime probe.
except ImportError:
    from _sha256 import sha256
import io
import os
import sys
import zipfile

STAGE = Path(__file__).resolve().parents[1] / 'build' / 'native-x64'
OPENSSL = '3.5.10'
SQLITE = '3.55.0'
BASE = 'https://raw.githubusercontent.com/python/cpython-bin-deps/ef8a8d56d8eb5285bef39a1c6c9887f48b9b9d58/amd64/'
SQL_URL = 'https://sqlite.org/2026/sqlite-dll-win-x64-3550000.zip'
ZIP_SHA3 = '5f7a30b2c16df8173222e9f2d32713ee894c0b8bc71e378d5880043ed3820a14'
PINS = {
    'libcrypto-3.dll': '2e9c9fc7863e9eeb8bc5a75b6e149425fe89e55bd6215928daeedba495baa01a',
    'libssl-3.dll': 'bb341d208efc9bd568ee39200c7fe590057a4ffc08f1553978e11cd740e0caa9',
    'sqlite3.dll': '1f6993a4eb45403b6bf7145a1f08193634aea21b69b84ee8ce5ce2861e7ac94d',
    'LICENSE.txt': 'ed72ce2b51ee58f117e5a021e2e04af158857f40269fbc03491f0b2a99dbcc96',
}
DLLS = {k:v for k,v in PINS.items() if k.endswith('.dll')}


def validate(name, data):
    if sha256(data).hexdigest() != PINS[name]:
        raise ValueError(f'Native dependency digest mismatch for {name}')


def checked_binaries():
    for name in PINS:
        validate(name, (STAGE/name).read_bytes())
    return [(str(STAGE/name), '.') for name in DLLS]


def prepare():
    import hashlib
    from urllib.request import urlopen
    STAGE.mkdir(parents=True, exist_ok=True)
    for name in PINS:
        path = STAGE / name
        if path.exists():
            validate(name, path.read_bytes())
            continue
        with urlopen(SQL_URL if name == 'sqlite3.dll' else BASE + name, timeout=60) as response:
            data = response.read(32*1024*1024)
        if name == 'sqlite3.dll':
            if hashlib.sha3_256(data).hexdigest() != ZIP_SHA3:
                raise ValueError('SQLite archive SHA3 mismatch')
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                data = z.read(name)
        validate(name, data)
        path.write_bytes(data)


def preload():
    import ctypes
    checked_binaries()
    if any(n in sys.modules for n in ('_ssl', '_hashlib', '_sqlite3')):
        raise RuntimeError('Test requires a fresh interpreter')
    for name in DLLS:
        ctypes.WinDLL(str(STAGE/name))
    import sqlite3, ssl
    if sqlite3.sqlite_version != SQLITE or ssl.OPENSSL_VERSION.split()[1] != OPENSSL:
        raise RuntimeError((sqlite3.sqlite_version, ssl.OPENSSL_VERSION))
    print(sqlite3.sqlite_version, ssl.OPENSSL_VERSION)


if __name__ == '__main__':
    if os.name != 'nt' or sys.maxsize < 2**32:
        raise SystemExit('Windows x64 required')
    prepare()
    checked_binaries()
    print('Verified', *PINS)
