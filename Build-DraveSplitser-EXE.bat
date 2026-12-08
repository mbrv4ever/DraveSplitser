@echo off
title DraveSplitser - EXE bouwen
cd /d "%~dp0"
set "PY=py -3.12"
%PY% -c "import torch, demucs, PyQt6, soundfile, PyInstaller, PIL, faster_whisper" || goto mislukt
%PY% make_icon.py || goto mislukt
rem gesplitste liedjes van de gebruiker bewaren tijdens het bouwen (PyInstaller wist dist)
if exist "dist\DraveSplitser\Gesplitst" (
  move "dist\DraveSplitser\Gesplitst" "_bewaar_gesplitst" >nul || (
    echo STOP: de map Gesplitst is in gebruik. Sluit de muziekspeler/verkenner en probeer opnieuw.
    exit /b 1
  )
)
if exist "dist\DraveSplitser\cache\modellen" move "dist\DraveSplitser\cache\modellen" "_bewaar_modellen" >nul || goto mislukt
%PY% -m PyInstaller --noconfirm --clean --windowed --onedir --name DraveSplitser --icon assets\icon.ico ^
  --collect-data demucs --collect-all soundfile --hidden-import julius ^
  --collect-all faster_whisper --collect-all ctranslate2 --collect-all onnxruntime --collect-data av --hidden-import extra ^
  --exclude-module torchaudio --exclude-module torchvision --exclude-module matplotlib --exclude-module tkinter ^
  --exclude-module PyQt6.QtWebEngineCore --exclude-module PyQt6.QtWebEngineWidgets --exclude-module PyQt6.QtQml ^
  --exclude-module PyQt6.QtQuick --exclude-module IPython --exclude-module pandas main.py
if errorlevel 1 goto mislukt
if not exist "dist\DraveSplitser\DraveSplitser.exe" goto mislukt
xcopy /e /i /y assets "dist\DraveSplitser\assets" >nul
if exist "_bewaar_gesplitst" move "_bewaar_gesplitst" "dist\DraveSplitser\Gesplitst" >nul
if exist DraveSplitser-Snelgids.pdf copy /y DraveSplitser-Snelgids.pdf "dist\DraveSplitser\" >nul
rem het model (80 MB) meegeven, dan werkt hij meteen offline (bewaarde kopie terug, anders alleen het gewone model)
if not exist "dist\DraveSplitser\cache" mkdir "dist\DraveSplitser\cache"
if exist "_bewaar_modellen" move "_bewaar_modellen" "dist\DraveSplitser\cache\modellen" >nul
if not exist "dist\DraveSplitser\cache\modellen\hf" if exist "D:\AI-modellen\demucs\hf" robocopy "D:\AI-modellen\demucs\hf" "dist\DraveSplitser\cache\modellen\hf" /E /XD models--adefossez--HTDemucs-ft /NFL /NDL /NJH /NJS >nul
echo.
echo KLAAR: dist\DraveSplitser\DraveSplitser.exe
exit /b 0
:mislukt
if exist "_bewaar_gesplitst" if not exist "dist\DraveSplitser\Gesplitst" (
  if not exist "dist\DraveSplitser" mkdir "dist\DraveSplitser"
  move "_bewaar_gesplitst" "dist\DraveSplitser\Gesplitst" >nul
)
if exist "_bewaar_modellen" if not exist "dist\DraveSplitser\cache\modellen" (
  if not exist "dist\DraveSplitser\cache" mkdir "dist\DraveSplitser\cache"
  move "_bewaar_modellen" "dist\DraveSplitser\cache\modellen" >nul
)
echo MISLUKT - kijk hierboven voor de fout.
exit /b 1
