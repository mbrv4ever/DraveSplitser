@echo off
title DraveSplitser
cd /d "%~dp0"
rem Kies een Python met torch + PyQt6 (NIET kaal python: dat is 3.14 zonder wheels)
for %%V in (3.12 3.11 3.10) do (
  py -%%V -c "import torch, demucs, PyQt6, soundfile" >nul 2>&1 && (
    start "" py -%%V main.py %*
    exit /b 0
  )
)
echo Geen geschikte Python gevonden. Installeer met:
echo   py -3.12 -m pip install torch --index-url https://download.pytorch.org/whl/cpu
echo   py -3.12 -m pip install demucs soundfile PyQt6
pause
