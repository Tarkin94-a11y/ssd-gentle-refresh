"""Run in a fresh Windows process before packaging."""
from native_deps import preload
preload()
import hashlib
import ssl
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path
import sys
from types import SimpleNamespace
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.core.safety import x_db

def check(ok):
    if not ok:
        raise RuntimeError('Native compatibility check failed')

check(hashlib.sha256(b'abc').hexdigest() == 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad')
ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
check(ctx.check_hostname and ctx.verify_mode == ssl.CERT_REQUIRED)
with tempfile.TemporaryDirectory() as d:
    api = SimpleNamespace(_data_dir=d)
    with closing(sqlite3.connect(Path(d)/'sgr20.sqlite')) as db:
        db.executescript("""CREATE TABLE v4hold(disk TEXT PRIMARY KEY,stamp TEXT,reason TEXT,sample TEXT);
            INSERT INTO v4hold VALUES ('test','1','SHA-256 mismatch','data');""")
    for _ in range(2):
        with closing(x_db(api)) as db:
            check(db.execute('pragma journal_mode').fetchone()[0] == 'wal')
            check(db.execute('pragma integrity_check').fetchone()[0] == 'ok')
            check(db.execute('select count(*) from integrity131').fetchone()[0] == 1)
print('TLS client, SHA-256, SQLite WAL, migration and reopen passed')
