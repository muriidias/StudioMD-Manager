@echo off
setlocal EnableExtensions

title Criar atalho do StudioMD Manager
cd /d "%~dp0"

echo.
echo ==========================================
echo   StudioMD Manager - Atalho no Desktop
echo ==========================================
echo.

set "SHORTCUT_TARGET="
set "SHORTCUT_MAIN="
set "SHORTCUT_KIND="
set "SHORTCUT_WORKDIR=%~dp0"
set "SHORTCUT_ICON=%~dp0assets\studiomd.ico"
set "APP_EXE=%~dp0dist\StudioMD Manager\StudioMD Manager.exe"
set "VENV_PYTHONW=%~dp0.venv\Scripts\pythonw.exe"

REM Prefere o aplicativo compilado, quando ele ja existe.
if exist "%APP_EXE%" (
    set "SHORTCUT_TARGET=%APP_EXE%"
    set "SHORTCUT_KIND=exe"
    goto target_found
)

REM Na versao de desenvolvimento, usa pythonw para nao abrir terminal.
if exist "%VENV_PYTHONW%" (
    set "SHORTCUT_TARGET=%VENV_PYTHONW%"
    set "SHORTCUT_MAIN=%~dp0main.py"
    set "SHORTCUT_KIND=python"
    goto target_found
)

REM Sem ambiente virtual, o run.bat mostra como corrigir a instalacao.
if exist "%~dp0run.bat" (
    set "SHORTCUT_TARGET=%~dp0run.bat"
    set "SHORTCUT_KIND=bat"
    goto target_found
)

echo ERRO: Nao foi encontrado um arquivo para iniciar o programa.
echo.
echo Verifique se este arquivo esta na pasta StudioMD_Manager.
echo.
pause
exit /b 1

:target_found
if defined STUDIOMD_DESKTOP_DIR (
    set "DESKTOP_DIR=%STUDIOMD_DESKTOP_DIR%"
) else (
    for /f "usebackq delims=" %%D in (`powershell.exe -NoProfile -Command "[Environment]::GetFolderPath('Desktop')"`) do (
        set "DESKTOP_DIR=%%D"
    )
)

if not defined DESKTOP_DIR (
    echo ERRO: O Windows nao informou o caminho da Area de Trabalho.
    echo.
    pause
    exit /b 1
)

set "SHORTCUT_PATH=%DESKTOP_DIR%\StudioMD Manager.lnk"

if not exist "%SHORTCUT_ICON%" (
    set "SHORTCUT_ICON=%SHORTCUT_TARGET%"
)

powershell.exe -NoProfile -ExecutionPolicy Bypass -Command ^
    "$ErrorActionPreference='Stop';" ^
    "$shell=New-Object -ComObject WScript.Shell;" ^
    "$shortcut=$shell.CreateShortcut($env:SHORTCUT_PATH);" ^
    "$shortcut.TargetPath=$env:SHORTCUT_TARGET;" ^
    "$shortcut.WorkingDirectory=$env:SHORTCUT_WORKDIR;" ^
    "$shortcut.Description='Abrir o StudioMD Manager';" ^
    "$shortcut.IconLocation=$env:SHORTCUT_ICON + ',0';" ^
    "$shortcut.WindowStyle=1;" ^
    "if($env:SHORTCUT_KIND -eq 'python'){" ^
    "$shortcut.Arguments=[char]34 + $env:SHORTCUT_MAIN + [char]34" ^
    "}else{$shortcut.Arguments=''};" ^
    "$shortcut.Save()"

if errorlevel 1 (
    echo.
    echo ERRO: Nao foi possivel criar o atalho.
    echo.
    pause
    exit /b 1
)

if not exist "%SHORTCUT_PATH%" (
    echo.
    echo ERRO: O Windows nao criou o arquivo do atalho.
    echo.
    pause
    exit /b 1
)

echo Atalho criado com sucesso!
echo.
echo Local:
echo %SHORTCUT_PATH%
echo.
echo Agora voce pode abrir o StudioMD Manager pelo novo icone.
echo.

if /i "%~1"=="/silent" (
    endlocal
    exit /b 0
)

pause
endlocal
exit /b 0
