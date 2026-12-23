# SHA-256 fingerprints of approved DER signing certificates. Empty until enrollment.
SIGNERS12 = frozenset()


def check_publisher12(path):
    if not SIGNERS12:
        return
    literal = os.path.abspath(path).replace("'", "''")
    code = ("$s=Get-AuthenticodeSignature -LiteralPath '" + literal + "';"
            "if($s.Status -ne 'Valid' -or !$s.SignerCertificate){throw 'Signature'};"
            "$h=[Security.Cryptography.SHA256]::Create();"
            "[BitConverter]::ToString($h.ComputeHash($s.SignerCertificate.RawData)).Replace('-','')|ConvertTo-Json")
    try:
        fingerprint = ps113(code, 45)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        raise ValueError("Authenticode verification unavailable") from exc
    if not isinstance(fingerprint, str) or not re.fullmatch('[A-F0-9]{64}',fingerprint) or fingerprint not in SIGNERS12:
        raise ValueError("Unexpected update signer")


def verify_saved_update(path,info):
    st=os.lstat(path)
    if getattr(st,'st_file_attributes',0)&0x400 or st.st_size!=info['size']:
        raise ValueError('Unexpected update file')
    with open(path,'rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=info['sha256']:
            raise ValueError('SHA-256 on disk')
    if info.get('tag'):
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
        with open(candidate+':Zone.Identifier','w',encoding='ascii') as zone:
            zone.write('[ZoneTransfer]\nZoneId=3\n')
        if SIGNERS12:
            signed = os.path.join(temp,'candidate.exe')
            os.rename(candidate,signed)
            candidate = signed
            verify_saved_update(candidate,info)
        os.rename(candidate,dest)  # Windows refuses to overwrite an existing destination.
        verify_saved_update(dest,info)
    return dest
