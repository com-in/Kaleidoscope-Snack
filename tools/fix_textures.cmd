@echo off
REM Normalize food textures and synchronize MCreator models.
cd /d "%~dp0.."
python tools\optimize_textures.py
if errorlevel 1 exit /b 1
echo Done. Food textures and models synchronized.
