import json
import os
import re
from pathlib import Path
from app.core.windows import FILE_ATTRIBUTE_REPARSE_POINT, VERSION, kernel32

RELEASE_REPO = "Tarkin94-a11y/ssd-gentle-refresh"

import urllib.request
import urllib.parse
import urllib.error

RELEASE_API='https://api.github.com/repos/'+RELEASE_REPO+'/releases/latest'
MAX_UPDATE=256*1024*1024

def release_version(tag):
    if not isinstance(tag,str) or not re.fullmatch(r'v[0-9]{1,6}\.[0-9]{1,6}(?:\.[0-9]{1,6})?',tag):
        raise ValueError("Invalid version")
    parts=tuple(map(int,tag[1:].split('.')))
    return parts+(0,)*(3-len(parts))

class UpdateRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        dest=urllib.parse.urlsplit(newurl)
        if (req.full_url==RELEASE_API or dest.scheme!='https' or
                dest.netloc not in ('release-assets.githubusercontent.com','objects.githubusercontent.com')):
            raise ValueError('Unexpected update redirect')
        return super().redirect_request(req,fp,code,msg,headers,newurl)

def update_open(url):
    headers={'User-Agent':'SSD-Gentle-Refresh/'+VERSION.split()[0],
             'Accept':'application/vnd.github+json' if url==RELEASE_API else 'application/octet-stream'}
    req=urllib.request.Request(url,headers=headers)
    return urllib.request.build_opener(UpdateRedirect()).open(req,timeout=15)

def latest_release():
    with update_open(RELEASE_API) as response:
        if response.status!=200:raise ValueError('HTTP')
        raw=response.read(1048577)
    if len(raw)>1048576:raise ValueError('Response too large')
    data=json.loads(raw)
    tag=data['tag_name']
    newer=release_version(tag)>release_version('v'+VERSION.split()[0])
    if data.get('draft') is not False or data.get('prerelease') is not False:
        raise ValueError('Not a stable release')
    result=dict(tag=tag,notes=str(data.get('body') or '')[:32000],newer=newer)
    if not newer:return result
    name='SSDGentleRefresh_'+tag+'.exe'
    url='https://github.com/'+RELEASE_REPO+'/releases/download/'+tag+'/'+name
    assets=[a for a in data['assets'] if a.get('name')==name]
    if data.get('immutable') is not True or len(assets)!=1:raise ValueError('Invalid release')
    asset=assets[0]
    size=asset.get('size')
    digest=asset.get('digest') or ''
    if (asset.get('browser_download_url')!=url or asset.get('state')!='uploaded' or
            type(size)!=int or not 0<size<=MAX_UPDATE or not re.fullmatch('sha256:[0-9a-f]{64}',digest)):
        raise ValueError('Invalid download metadata')
    return dict(result,name=name,url=url,size=size,sha256=digest[7:])

FILE_NAMED_STREAMS = 0x00040000

def update_directory():
    import ctypes
    from ctypes import wintypes
    import stat
    local=os.environ.get('LOCALAPPDATA','')
    if not re.match(r'^[A-Za-z]:[\\/]',local):
        raise PermissionError('Missing local application data directory')
    if kernel32.GetDriveTypeW(local[:3]) not in (2,3):raise PermissionError('Local drive required')
    flags=wintypes.DWORD(0)
    if not kernel32.GetVolumeInformationW(local[:3],None,0,None,None,ctypes.byref(flags),None,0) or not (flags.value & FILE_NAMED_STREAMS):
        raise OSError('NTFS named streams required for update directory (Zone.Identifier)')
    path=os.path.join(local,'SSDGentleRefresh','Updates')
    for folder in reversed((Path(path),*Path(path).parents)):
        if not os.path.lexists(folder):folder.mkdir()
        st=os.lstat(folder)
        if not stat.S_ISDIR(st.st_mode) or st.st_file_attributes & FILE_ATTRIBUTE_REPARSE_POINT:
            raise PermissionError("Redirected update directory")
    return path
