@echo off
REM ============================================================
REM  Abre o Google Chrome com CORS/Same-Origin Policy desabilitado.
REM  Uso exclusivo para desenvolvimento local (ex: Angular 4200 -> PJe 8080).
REM  NAO use esta instancia para navegacao normal.
REM ============================================================

setlocal

REM Diretorio de perfil isolado (obrigatorio para a flag funcionar)
set "PROFILE_DIR=C:\dev\chrome-cors-dev"

REM Localiza o executavel do Chrome nos caminhos padrao
set "CHROME="
if exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe" set "CHROME=%ProgramFiles%\Google\Chrome\Application\chrome.exe"
if exist "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe" set "CHROME=%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"
if exist "%LocalAppData%\Google\Chrome\Application\chrome.exe" set "CHROME=%LocalAppData%\Google\Chrome\Application\chrome.exe"

if "%CHROME%"=="" (
    echo [ERRO] Chrome nao encontrado nos caminhos padrao.
    echo Ajuste a variavel CHROME neste script apontando para o chrome.exe.
    pause
    exit /b 1
)

echo Fechando janelas do Chrome abertas (necessario para a flag ter efeito)...
taskkill /F /IM chrome.exe /T >nul 2>&1

REM Pequena pausa para o Chrome encerrar completamente
timeout /t 2 /nobreak >nul

echo Abrindo Chrome SEM CORS...
echo Perfil isolado: %PROFILE_DIR%
start "" "%CHROME%" --disable-web-security --disable-site-isolation-trials --user-data-dir="%PROFILE_DIR%"

endlocal
