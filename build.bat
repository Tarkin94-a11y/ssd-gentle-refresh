@echo off
setlocal
echo Building SSD Gentle Refresh v10.2 WebView...
python -m pip install -r requirements.txt
if errorlevel 1 exit /b 1

pyinstaller --onefile --console --hide-console hide-early --clean ^
  --icon="assets\ssd_felcar.ico" ^
  --add-data "assets\ssd_felcar.ico;." ^
  --name SSDGentleRefresh_v10.2 ^
  "src\ssd_gentle_refresh_v10.2_webview.py"

if errorlevel 1 exit /b 1
echo.
echo Build complete: dist\SSDGentleRefresh_v10.2.exe
endlocal
