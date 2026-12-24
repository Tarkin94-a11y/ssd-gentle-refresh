# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['src/ssd_gentle_refresh_v13.0.1_webview.py'],
    pathex=[],
    binaries=[],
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
    name='SSDGentleRefresh_v13.0.1',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    version='assets/version13.txt',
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
