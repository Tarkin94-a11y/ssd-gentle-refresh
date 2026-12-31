"""CycloneDX inventory from PyInstaller's actual Analysis and local package metadata."""
from pathlib import Path
import ast, json, hashlib, sys, platform, importlib.metadata as md, zipfile
from native_deps import SQLITE, OPENSSL, STAGE, checked_binaries
checked_binaries()
root=Path(__file__).resolve().parents[1]
import argparse
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--dist', type=Path, default=root/'dist',
                    help='Directory containing the executable from the latest PyInstaller build')
dist = parser.parse_args().dist
from release_checks import source_version
version=source_version()
exe=dist/f'SSDGentleRefresh_v{version}.exe'
analysis=ast.literal_eval((root/'build'/exe.stem/'Analysis-00.toc').read_text('utf8'))
components=[]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def add(name,version,license,hash=None,kind='library',**kw):
    c=dict(type=kind,name=name,version=version,licenses=[dict(license=dict(name=license))],**kw)
    if hash:c.update(hashes=[{'alg':'SHA-256','content':hash}])
    return c
app=add('SSD Gentle Refresh',version,'GPL-3.0-only',digest(exe),'application')
packages={'pywebview':'BSD-3-Clause','pythonnet':'MIT','clr_loader':'MIT','cffi':'MIT-0',
 'pycparser':'BSD-3-Clause','typing_extensions':'PSF-2.0','proxy_tools':'MIT metadata and upstream BSD notice','bottle':'MIT',
 'packaging':'Apache-2.0 OR BSD-2-Clause','setuptools':'MIT and bundled notices',
 'pyinstaller':'GPL-2.0-or-later with bootloader exception'}
mapped={'webview':'pywebview','clr':'pythonnet','_distutils_hack':'setuptools','_cffi_backend':'cffi'}
names=set()
for group in analysis:
    if not isinstance(group,list):continue
    for row in group:
        if not isinstance(row,tuple) or len(row)!=3:continue
        rel,src,tag=row
        if rel.lower().endswith('.jar') or rel.lower().startswith(('api-ms-win-', 'ucrtbase.dll')):continue
        p=Path(src)
        if 'site-packages' in p.parts:
            package=p.parts[p.parts.index('site-packages')+1].split('.')[0].lower()
            names.add(mapped.get(package,package))
        if tag in ('BINARY','EXTENSION','DATA') and p.is_file():
            name=p.name.lower()
            lic='PSF-2.0 and CPython notices'
            if name.startswith(('api-ms-','ucrt','vcruntime')):lic='Microsoft runtime terms'
            elif name.startswith('libffi'):lic='libffi MIT'
            elif name.startswith('sqlite3'):lic='SQLite public domain'
            elif name.startswith(('libssl','libcrypto')):lic='Apache-2.0'
            elif 'webview2' in name:lic='Microsoft WebView2 SDK terms (see WebView2_LICENSE.txt)'
            elif name=='dom_json.js':lic='MIT (Alex Zaslavsky)'
            elif name=='ssd_felcar.ico':lic='Project artwork'
            elif 'site-packages' in p.parts:lic=packages.get(mapped.get(package,package),'Review package notice')
            components.append(add(rel.replace('\\','/'),digest(p)[:12],lic,digest(p),'file'))
if names-packages.keys():raise ValueError('Unreviewed packages: '+str(names-packages.keys()))
with zipfile.ZipFile(dist/'THIRD_PARTY_NOTICES.zip','w',zipfile.ZIP_DEFLATED) as z:
    z.write(Path(sys.base_prefix,'LICENSE.txt'),'CPython/LICENSE.txt')
    z.write(STAGE/'LICENSE.txt','OpenSSL/LICENSE.txt')
    z.write(root/'docs/THIRD_PARTY.md','THIRD_PARTY.md')
    z.write(root/'LICENSE','SSD-Gentle-Refresh/LICENSE')
    for notice in sorted((root/'docs/notices').glob('*.txt')):
        z.write(notice,'upstream/'+notice.name)
    for key in sorted(names):
        d=md.distribution(key)
        components.append(add(key,d.version,packages[key],purl=f'pkg:pypi/{key.replace("_","-")}@{d.version}'))
        for f in d.files or []:
            if f.name.upper().startswith(('LICENSE','COPYING','NOTICE','AUTHORS')):
                z.write(d.locate_file(f),key+'/'+str(f).replace('../',''))
for args in [('CPython',platform.python_version(),'PSF-2.0'),('SQLite',SQLITE,'Public domain'),('OpenSSL','OpenSSL '+OPENSSL,'Apache-2.0'),('domJSON','0.1.2','MIT')]:
    components.append(add(*args))
# Report bundled copies separately from packages installed at the top level.
from importlib.metadata import distributions
vendor=Path(md.distribution('setuptools').locate_file('setuptools/_vendor'))
for pkg in sorted(distributions(path=[str(vendor)]),key=lambda d:d.name):
    lic=pkg.metadata.get('License-Expression') or pkg.metadata.get('License')
    if not lic and (pkg.name,pkg.version) in {('backports.tarfile','1.2.0'),('jaraco.text','4.0.0')}:
        text=pkg.read_text('LICENSE') or ''
        if 'Permission is hereby granted, free of charge' in text and 'THE SOFTWARE IS PROVIDED' in text:
            lic='MIT'
    lic=lic or 'See setuptools vendor notices'
    components.append(add(pkg.name,pkg.version,lic.splitlines()[0],group='setuptools._vendor'))
for file in components[:]:
    base=Path(file['name']).name.lower()
    if base=='microsoft.web.webview2.core.dll':
        components.append(add('Microsoft.Web.WebView2','1.0.3856.49','Microsoft WebView2 SDK terms'))
    if base.startswith('libffi-') and base.endswith('.dll'):
        components.append(add('libffi','ABI '+base[7:-4],'MIT',file['hashes'][0]['content']))
components=list({json.dumps(c,sort_keys=True):c for c in components}.values())
from native_inventory import write_record
write_record(root, exe, components, app['hashes'][0]['content'])
s={'bomFormat':'CycloneDX','specVersion':'1.5','version':1,'metadata':{'component':app},'components':components}
(dist/'SBOM.cdx.json').write_text(json.dumps(s,indent=2),encoding='utf8')
(exe.with_suffix('.exe.sha256')).write_text(digest(exe)+'  '+exe.name+'\n',encoding='ascii')
print(len(components),'components and files',digest(exe))
