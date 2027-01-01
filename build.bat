@echo off
setlocal
cd /d "%~dp0"
python -m pip install -r requirements.txt || exit /b 1
python tools\assemble.py --check || exit /b 1
python tools\regression.py --modules || exit /b 1
python tools\regression.py || exit /b 1
python tools\native_deps.py || exit /b 1
python tools\test_runtime.py || exit /b 1
python -m PyInstaller --clean --noconfirm SSDGentleRefresh_v15.0.5.spec || exit /b 1
python tools\inventory.py || exit /b 1
echo Build ready in dist
endlocal
