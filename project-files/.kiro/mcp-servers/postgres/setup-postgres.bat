@echo off
rem Configura os MCP de banco de dados do PJe: pede usuario/senha de cada grupo e cria os arquivos.
rem Se o Python 3 nao estiver instalado, instala automaticamente via winget.
setlocal
set "PYEXE="

call :findpython
if defined PYEXE goto :run

echo Python 3 nao encontrado nesta maquina.
where winget >nul 2>nul
if errorlevel 1 goto :nowinget

echo Instalando Python 3.12 para o seu usuario, via winget. Aguarde...
winget install --id Python.Python.3.12 --scope user --silent --accept-package-agreements --accept-source-agreements
call :findpython
if defined PYEXE goto :run

echo.
echo A instalacao terminou, mas o Python ainda nao foi localizado.
echo Feche esta janela e execute o setup-postgres.bat novamente.
pause
exit /b 1

:nowinget
echo O winget nao esta disponivel. Instale o Python 3 manualmente em
echo https://www.python.org/downloads/  marcando "Add python.exe to PATH"
echo e execute o setup-postgres.bat novamente.
pause
exit /b 1

:run
"%PYEXE%" "%~dp0setup_postgres.py"
echo.
pause
exit /b 0

:findpython
set "PYEXE="
rem 1) launcher py
py -3 -c "import sys" >nul 2>nul
if not errorlevel 1 (
  for /f "delims=" %%I in ('py -3 -c "import sys;print(sys.executable)"') do set "PYEXE=%%I"
  if defined PYEXE exit /b 0
)
rem 2) python no PATH (ignora o atalho falso da Microsoft Store)
python -c "import sys" >nul 2>nul
if not errorlevel 1 (
  for /f "delims=" %%I in ('python -c "import sys;print(sys.executable)"') do set "PYEXE=%%I"
  if defined PYEXE exit /b 0
)
rem 3) instalacao por usuario ainda fora do PATH desta janela
for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do (
  if exist "%%D\python.exe" set "PYEXE=%%D\python.exe"
)
exit /b 0
