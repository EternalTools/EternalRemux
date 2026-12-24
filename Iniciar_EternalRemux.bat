@echo off
setlocal
chcp 65001 >nul
title EternalRemux
cd /d "%~dp0"

rem  Dois cliques abre o programa. Arrastar uma ISO (ou a pasta do disco) para cima deste arquivo abre ja com ela.

for %%F in (EternalRemux_gui.py EternalRemux_idioma.py EternalRemux_en.py EternalRemux_core.py EternalRemux_bd.py EternalRemux_udf.py) do if not exist "%%F" (
  echo.
  echo  Falta o arquivo: %%F
  echo  Missing file: %%F
  echo  %~dp0
  echo  Coloque todos os arquivos do EternalRemux na mesma pasta.
  echo  Put all EternalRemux files in the same folder.
  echo.
  pause
  exit /b 1
)

call :procurar
if defined PY goto :run

echo.
echo  Instalando o PySide6 (a parte da janela) - so na primeira vez...
echo  Installing PySide6, the windows library - first time only...
echo.
python -m pip install "PySide6==6.12.0"
if errorlevel 1 py -3 -m pip install "PySide6==6.12.0"
call :procurar
if defined PY goto :run

echo.
echo  Nao consegui instalar. Confira se o Python 3 esta instalado (python.org, marcando
echo  "Add python.exe to PATH") e rode este arquivo de novo.
echo  Could not install. Check that Python 3 is installed, from python.org with "Add python.exe to PATH" checked, and run this file again.
echo.
pause
exit /b 1

:run
echo.
echo  Abrindo o EternalRemux... (nao feche esta janela)
%PY% EternalRemux_gui.py %*
if errorlevel 1 pause
exit /b

:procurar
set "PY="
python -c "import PySide6" >nul 2>&1
if not errorlevel 1 set "PY=python"
if defined PY exit /b 0
py -3 -c "import PySide6" >nul 2>&1
if not errorlevel 1 set "PY=py -3"
exit /b 0
