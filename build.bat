@echo off
setlocal
echo Building SSD Gentle Refresh v9.19.11 WebView...
python -m pip install -r requirements.txt
if errorlevel 1 exit /b 1

pyinstaller --onefile --console --hide-console hide-early --clean ^
  --icon="assets\ssd_felcar.ico" ^
  --add-data "assets\ssd_felcar.ico;." ^
  --name SSDGentleRefresh_v9.19.11 ^
  "src\ssd_gentle_refresh_v9.19.11_webview.py"

if errorlevel 1 exit /b 1
echo.
echo Build complete: dist\SSDGentleRefresh_v9.19.11.exe
endlocal
