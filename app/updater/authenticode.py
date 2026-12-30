import hashlib
import os
import re
import subprocess
import tempfile
import time
from app.backup.windows import ps113
from app.core.windows import VERSION
from app.updater.release import latest_release, release_version, update_open

# SHA-256 fingerprints of approved DER signing certificates. Empty until enrollment.
SIGNERS12 = frozenset()


def check_publisher12(path):
    if not SIGNERS12:
        raise ValueError('Instalace zablokována, chybí otisk vydavatele. / Installation blocked: no trusted publisher configured.')
    code = ("$s=Get-AuthenticodeSignature -LiteralPath $env:SGR_SIGNED_PATH;"
            "if($s.Status -ne 'Valid' -or !$s.SignerCertificate){throw 'Signature'};"
            "$h=[Security.Cryptography.SHA256]::Create();"
            "[BitConverter]::ToString($h.ComputeHash($s.SignerCertificate.RawData)).Replace('-','')|ConvertTo-Json")
    try:
        fingerprint = ps113(code, 45, env_extra={'SGR_SIGNED_PATH':os.path.abspath(path)})
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        raise ValueError("Authenticode verification unavailable") from exc
    if not isinstance(fingerprint, str) or not re.fullmatch('[A-F0-9]{64}',fingerprint) or fingerprint not in SIGNERS12:
        raise ValueError("Unexpected update signer")


def verify_saved_update(path,info,*,verify_signer=True):
    import stat
    st=os.lstat(path)
    if not stat.S_ISREG(st.st_mode):raise ValueError("Regular file required")
    if st.st_nlink!=1 or getattr(st,'st_file_attributes',0)&0x400 or st.st_size!=info['size']:
        raise ValueError('Unexpected update file')
    with open(path,'rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=info['sha256']:
            raise ValueError('SHA-256 on disk')
    if verify_signer:
        check_publisher12(path)

def verified_download(tag,folder,expected=None):
    if release_version(tag)<=release_version('v'+VERSION.split()[0]):raise ValueError('Version')
    info=latest_release()
    if tag!=info['tag'] or (expected is not None and expected!=info['sha256']):
        raise ValueError('Version changed')
    dest=os.path.join(folder,info['name'])
    if os.path.lexists(dest):raise FileExistsError(dest)
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        candidate=os.path.join(temp,'download.part')
        digest=hashlib.sha256()
        left=info['size']
        deadline=time.monotonic()+180
        with update_open(info['url']) as response,open(candidate,'xb') as f:
            if response.status!=200:raise ValueError('HTTP')
            while left:
                if time.monotonic()>deadline:raise TimeoutError()
                block=response.read(min(left,262144))
                if not block:raise ValueError('Incomplete download')
                f.write(block)
                digest.update(block)
                left-=len(block)
            if response.read(1) or digest.hexdigest()!=info['sha256']:
                raise ValueError('SHA-256')
        # Keep Windows Internet zone checks when opening the downloaded executable.
        try:
            with open(candidate+':Zone.Identifier','w',encoding='ascii') as zone:
                zone.write('[ZoneTransfer]\nZoneId=3\n')
        except FileNotFoundError as exc:
            raise OSError('Named streams (:Zone.Identifier) unavailable') from exc
        if SIGNERS12:
            signed = os.path.join(temp,'candidate.exe')
            os.rename(candidate,signed)
            candidate = signed
            verify_saved_update(candidate,info)
        identity=os.lstat(candidate)
        os.rename(candidate,dest)  # Windows refuses to overwrite an existing destination.
        try:verify_saved_update(dest,info,verify_signer=bool(SIGNERS12))
        except Exception:
            try:
                current=os.lstat(dest)
                if identity.st_ino and os.path.samestat(identity,current):os.unlink(dest)
            except OSError:pass
            raise
    return dest
