@echo off
setlocal EnableExtensions

title Criar pacote para compartilhar - StudioMD Manager
cd /d "%~dp0"

set "APP_NAME=StudioMD Manager"
set "APP_DIR=%~dp0dist\%APP_NAME%"
set "APP_EXE=%APP_DIR%\%APP_NAME%.exe"
set "SHARE_DIR=%~dp0Compartilhar"
set "ZIP_FILE=%SHARE_DIR%\StudioMD-Manager-Windows.zip"

echo.
echo ==============================================
echo   Criar pacote para compartilhar o StudioMD
echo ==============================================
echo.

echo Gerando a versao mais recente do aplicativo...
call "%~dp0build_windows.bat" /nopause /noexplorer

if errorlevel 1 (
    echo.
    echo ERRO: Nao foi possivel gerar o aplicativo.
    echo O pacote nao foi criado.
    echo.
    pause
    exit /b 1
)

if not exist "%APP_EXE%" (
    echo.
    echo ERRO: O aplicativo gerado nao foi encontrado em:
    echo %APP_EXE%
    echo.
    pause
    exit /b 1
)

copy /y "%~dp0COMO-ABRIR-O-STUDIOMD.txt" "%APP_DIR%\COMO-ABRIR-O-STUDIOMD.txt" >nul
if errorlevel 1 (
    echo.
    echo ERRO: Nao foi possivel incluir as instrucoes no pacote.
    echo.
    pause
    exit /b 1
)

if not exist "%SHARE_DIR%" mkdir "%SHARE_DIR%"

echo Criando o arquivo ZIP...
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -Command ^
    "$ErrorActionPreference = 'Stop';" ^
    "$source = [System.IO.Path]::GetFullPath('%APP_DIR%');" ^
    "$zip = [System.IO.Path]::GetFullPath('%ZIP_FILE%');" ^
    "if (Test-Path -LiteralPath $zip) { Remove-Item -LiteralPath $zip -Force };" ^
    "Compress-Archive -LiteralPath $source -DestinationPath $zip -CompressionLevel Optimal"

if errorlevel 1 (
    echo.
    echo ERRO: Nao foi possivel criar o ZIP.
    echo.
    pause
    exit /b 1
)

echo.
echo ==============================================
echo   Pacote criado com sucesso!
echo ==============================================
echo.
echo Envie este arquivo:
echo.
echo   %ZIP_FILE%
echo.
echo Quem receber deve extrair o ZIP e abrir:
echo   StudioMD Manager\StudioMD Manager.exe
echo.

explorer.exe /select,"%ZIP_FILE%"
pause
endlocal
exit /b 0
