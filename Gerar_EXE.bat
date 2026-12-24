@echo off
setlocal
chcp 65001 >nul
title Gerar o EternalRemux.exe
cd /d "%~dp0"

rem  Uso:  Gerar_EXE.bat            -> pasta dist\EternalRemux com o EternalRemux.exe (recomendado)
rem         Gerar_EXE.bat arquivo    -> um unico dist\EternalRemux.exe

if /i "%~1"=="arquivo" set "ETERNALREMUX_UM_ARQUIVO=1"

for %%F in (EternalRemux_gui.py EternalRemux_idioma.py EternalRemux_en.py EternalRemux_core.py EternalRemux_bd.py EternalRemux_udf.py EternalRemux.spec icone.png EternalRemux.ico) do if not exist "%%F" (
  echo.
  echo  Falta o arquivo: %%F
  echo  Missing file: %%F
  echo  Coloque todos os arquivos do EternalRemux na mesma pasta.
  echo  Put all EternalRemux files in the same folder.
  echo.
  pause
  exit /b 1
)

set "PY="
python -c "import sys" >nul 2>&1
if not errorlevel 1 set "PY=python"
if not defined PY (
  py -3 -c "import sys" >nul 2>&1
  if not errorlevel 1 set "PY=py -3"
)
if not defined PY (
  echo.
  echo  Python 3 nao encontrado. Instale em python.org marcando "Add python.exe to PATH".
  echo  Python 3 not found. Install it from python.org with "Add python.exe to PATH" checked.
  echo.
  pause
  exit /b 1
)

echo.
echo  Instalando os componentes (so demora na primeira vez)...
echo  Installing the components, only slow the first time...
%PY% -m pip install pyinstaller "PySide6==6.12.0"
if errorlevel 1 goto :erro

echo.
echo  Gerando o programa (pode levar alguns minutos)...
echo  Building the program, this may take a few minutes...
%PY% -m PyInstaller EternalRemux.spec --noconfirm --clean
if errorlevel 1 goto :erro

echo.
echo  Pronto!
if defined ETERNALREMUX_UM_ARQUIVO (
  echo  dist\EternalRemux.exe
  explorer dist
) else (
  echo  dist\EternalRemux\EternalRemux.exe
  explorer dist\EternalRemux
)
echo.
echo  O FFmpeg nao vai junto: coloque ffmpeg.exe e ffprobe.exe ao lado do EternalRemux.exe,
echo  ou rode no Prompt de Comando:  winget install Gyan.FFmpeg
echo.
pause
exit /b 0

:erro
echo.
echo  Deu erro. Copie o texto acima e relate em github.com/EternalTools/EternalRemux/issues
echo.
pause
exit /b 1
