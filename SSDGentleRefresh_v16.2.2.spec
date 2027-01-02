# -*- mode: python ; coding: utf-8 -*-


from pathlib import Path
import sys

sys.path.insert(0, SPECPATH)
from tools.ui_bundle import render_ui
from tools.native_deps import checked_binaries

generated = Path(workpath) / "embedded"
generated.mkdir(parents=True, exist_ok=True)
(generated / "sgr_embedded_ui.py").write_text(
    "HTML_UI = " + repr(render_ui()) + "\n", encoding="utf-8"
)

a = Analysis(
    ['app/__main__.py'],
    pathex=[SPECPATH, str(generated)],
    binaries=checked_binaries(),
    datas=[('assets/ssd_felcar.ico', '.')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
# WebView2 on Windows 10/11 uses the OS Universal CRT. Omit Android support.
a.datas = [item for item in a.datas if not item[0].lower().endswith('.jar')]
a.binaries = [item for item in a.binaries if not item[0].lower().startswith(('api-ms-win-', 'ucrtbase.dll'))]
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='SSDGentleRefresh_v16.2.2',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    version='assets/version16.txt',
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['assets/ssd_felcar.ico'],
    hide_console='hide-early',
)
