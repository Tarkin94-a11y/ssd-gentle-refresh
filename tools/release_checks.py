"""Check current release identifiers and the trusted Windows build before upload."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
VERSION_PATTERN = r'[0-9]+\.[0-9]+(?:\.[0-9]+)?'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def source_version():
    text = (ROOT / 'app/core/windows.py').read_text('utf8')
    values = re.findall(r'^VERSION\s*=\s*["\']([^"\']+)["\']\s*$', text, re.M)
    require(len(values) == 1 and re.fullmatch(VERSION_PATTERN, values[0]),
            'Expected one numeric VERSION in app/core/windows.py')
    return values[0]


def check_tag(version, ref):
    if ref.startswith('refs/tags/'):
        require(ref == 'refs/tags/v' + version, f'{ref} does not match v{version}')


def check_source(version):
    stem = 'SSDGentleRefresh_v' + version
    spec = (ROOT / (stem + '.spec')).read_text('utf8')
    require(f"name='{stem}'" in spec, 'Unexpected PyInstaller EXE name')
    require(f'{stem}.spec' in (ROOT / 'build.bat').read_text('utf8'), 'Stale build.bat')
    resource = re.search(r"version='([^']+)'", spec)
    require(resource, 'Missing Windows version resource')
    metadata = (ROOT / resource[1]).read_text('utf8')
    parts = version.split('.')
    fixed = ','.join(parts + ['0'] * (4 - len(parts)))
    for field in ('filevers', 'prodvers'):
        require(f'{field}=({fixed})' in metadata.replace(' ', ''), f'Wrong {field}')
    for key, value in [('OriginalFilename', stem + '.exe'), ('FileVersion', fixed.replace(',', '.')),
                       ('ProductVersion', fixed.replace(',', '.'))]:
        require(f"StringStruct('{key}','{value}')" in metadata, f'Wrong resource {key}')

    # Only current labels are checked. Archived release notes and asset links keep their versions.
    current_labels = {
        'main.py': ('SSDGentleRefresh.v', 'SSD Gentle Refresh v'),
        'ui/index.html': ('<title>SSD Gentle Refresh v',),
        'ui/js/app.js': ('version: "',),
        'ui/js/community.js': ('SSD Gentle Refresh v',),
        'ui/js/graph.js': ('version || "',),
        'ui/js/heatmap.js': ('SSD Gentle Refresh ',),
        'ui/js/help.js': ('<h3>', '<h3>Windows · '),
        'ui/js/updates.js': ("version||'",),
    }
    for name, prefixes in current_labels.items():
        data = (ROOT / 'app' / name).read_text('utf8')
        for prefix in prefixes:
            found = re.findall(re.escape(prefix) + '(' + VERSION_PATTERN + ')', data)
            require(set(found) == {version}, f'{name} has inconsistent versions {found}')
    header = (ROOT / 'app/ui/index.html').read_text('utf8')
    require(re.search(r'id="verLabel"[^>]*>v' + re.escape(version) + r'</span>', header),
            'Wrong version in the application header')
    for lang in ('cs', 'en'):
        base = ROOT / 'app/ui/translations'
        labels = json.loads((base / (lang + '.json')).read_text('utf8'))
        for key in ('help.wizard_14_0', 'help.ssd_gentle_refresh_14_0_user_guide'):
            require(version in labels[key].splitlines()[0].split(), f'{lang} {key} version mismatch')
        help_text = (base / f'help.{lang}.html').read_text('utf8')
        require(f'<h3>Pro v{version}</h3>' in help_text, f'Stale {lang} help')
        other = 'What even v' if lang == 'en' else 'nepřesune ani v'
        require(re.findall(other + '(' + VERSION_PATTERN + ')', help_text) == [version],
                f'Stale {lang} system help')
        guide = ROOT / f'docs/GUIDE_{parts[0]}_{lang.upper()}.md'
        require(guide.read_text('utf8').startswith(f'# SSD Gentle Refresh {version} '),
                f'Wrong guide title in {guide}')
        readme = (ROOT / ('README.md' if lang == 'en' else 'README_CS.md')).read_text('utf8')
        report = 'docs/TESTS_' + version.replace('.', '_') + '.md'
        require(report in readme and (ROOT / report).is_file(), f'Wrong test report for {lang}')

    sys.path.insert(0, str(ROOT))
    from app.updater.install import UPDATE_TAG
    require(UPDATE_TAG == 'v' + version, 'Updater version mismatch')
    return stem


def check_digests(exe, version):
    require(exe.is_file() and exe.stat().st_size > 0, f'Missing or empty {exe}')
    with exe.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    checksum = exe.with_suffix('.exe.sha256').read_text('ascii').rstrip('\r\n')
    require(checksum == f'{digest}  {exe.name}', 'Checksum or filename mismatch')
    bom = json.loads((exe.parent / 'SBOM.cdx.json').read_text('utf8'))
    app = bom['metadata']['component']
    require((app['type'], app['name'], app['version']) ==
            ('application', 'SSD Gentle Refresh', version), 'SBOM application mismatch')
    hashes = [h['content'] for h in app['hashes'] if h['alg'] == 'SHA-256']
    require(hashes == [digest], 'SBOM digest mismatch')
    return digest


def check_metadata(exe, version):
    import pefile
    parts = [int(x) for x in version.split('.')]
    parts.extend([0] * (4 - len(parts)))
    with pefile.PE(str(exe)) as pe:
        fixed = pe.VS_FIXEDFILEINFO[0]
        for field in ('FileVersion', 'ProductVersion'):
            high, low = getattr(fixed, field + 'MS'), getattr(fixed, field + 'LS')
            require([high >> 16, high & 65535, low >> 16, low & 65535] == parts,
                    f'Wrong binary {field}')
        tables = [t.entries for group in pe.FileInfo for item in group
                  for t in getattr(item, 'StringTable', [])]
        require(tables, 'Missing version strings')
        for table in tables:
            require(table[b'OriginalFilename'] == exe.name.encode(), 'Wrong OriginalFilename')
            for key in (b'FileVersion', b'ProductVersion'):
                require(table[key] == '.'.join(map(str, parts)).encode(), f'Wrong {key!r}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-dist', type=Path, help='Directory of a trusted local build')
    args = parser.parse_args()
    version = source_version()
    check_tag(version, os.getenv('GITHUB_REF', ''))
    stem = check_source(version)
    if args.verify_dist:
        from check_package import check_preview
        exe = args.verify_dist.resolve() / (stem + '.exe')
        digest = check_digests(exe, version)
        check_metadata(exe, version)
        check_preview(exe)
        require(check_digests(exe, version) == digest, 'Build changed during startup probe')
        print(f'{exe.name} verified, SHA-256 {digest}')
    elif os.getenv('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf8') as output:
            print(f'stem={stem}', file=output)
    print(f'Version checks passed for v{version}')


if __name__ == '__main__':
    main()
