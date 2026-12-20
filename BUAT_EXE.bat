@echo off
cd /d "%~dp0"
echo Bikin DesktopCat.exe, tunggu bentar...
python -m pip install pyinstaller
python -m PyInstaller --onefile --windowed --name DesktopCat --add-data "assets;assets" main.py
echo.
echo Beres, exe-nya ada di folder dist
pause
