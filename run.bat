@echo off
setlocal EnableExtensions

title StudioMD Manager
cd /d "%~dp0"

REM Garante uma saida de texto consistente no Python.
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"

if not exist "%~dp0main.py" (
    echo.
    echo ==========================================
    echo ERRO: main.py nao foi encontrado.
    echo ==========================================
    echo.
    echo Coloque o run.bat na pasta principal do projeto.
    echo Pasta atual: %~dp0
    echo.
    pause
    exit /b 1
)

REM Primeiro procura o Python do proprio projeto.
set "PYTHON_EXE="

for %%D in (.venv .venv-1 venv env) do (
    if exist "%~dp0%%D\Scripts\python.exe" (
        set "PYTHON_EXE=%~dp0%%D\Scripts\python.exe"
        goto python_encontrado
    )
)

REM Depois tenta o Python instalado no Windows.
where python >nul 2>&1
if not errorlevel 1 (
    set "PYTHON_EXE=python"
    goto python_encontrado
)

REM Por ultimo, tenta o Python Launcher.
where py >nul 2>&1
if not errorlevel 1 (
    set "PYTHON_EXE=py"
    goto python_encontrado
)

echo.
echo ==========================================
echo ERRO: Python nao foi encontrado.
echo ==========================================
echo.
echo Instale o Python ou crie o ambiente virtual:
echo.
echo     py -m venv .venv
echo.
pause
exit /b 1

:python_encontrado
echo.
echo ==========================================
echo          StudioMD Manager
echo ==========================================
echo.

REM O projeto utiliza recursos que exigem Python 3.10 ou superior.
"%PYTHON_EXE%" -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
if errorlevel 1 (
    echo ERRO: O StudioMD Manager requer Python 3.10 ou superior.
    echo.
    "%PYTHON_EXE%" --version
    echo.
    pause
    exit /b 1
)

echo Python encontrado:
"%PYTHON_EXE%" --version
echo.
echo Verificando dependencias...

REM fpdf2 e importado no codigo pelo nome fpdf.
"%PYTHON_EXE%" -c "import customtkinter; import qrcode; from PIL import Image; from fpdf import FPDF" >nul 2>&1
if errorlevel 1 (
    echo.
    echo ==========================================
    echo ERRO: Existem bibliotecas ausentes.
    echo ==========================================
    echo.

    if exist "%~dp0requirements.txt" (
        echo Execute este comando:
        echo.
        echo     "%PYTHON_EXE%" -m pip install -r requirements.txt
    ) else (
        echo O arquivo requirements.txt nao foi encontrado.
        echo Execute este comando:
        echo.
        echo     "%PYTHON_EXE%" -m pip install customtkinter Pillow fpdf2 qrcode[pil]
    )

    echo.
    pause
    exit /b 1
)

echo Dependencias encontradas.
echo.
echo Iniciando o sistema...
echo.

"%PYTHON_EXE%" "%~dp0main.py"
set "APP_EXIT_CODE=%ERRORLEVEL%"

if not "%APP_EXIT_CODE%"=="0" (
    echo.
    echo ==========================================
    echo O programa foi encerrado com erro.
    echo Codigo do erro: %APP_EXIT_CODE%
    echo ==========================================
    echo.
    echo Consulte tambem o arquivo de log em:
    echo %%LOCALAPPDATA%%\StudioMD Manager\studiomd.log
    echo.
    pause
    endlocal
    exit /b %APP_EXIT_CODE%
)

echo.
echo O StudioMD Manager foi encerrado normalmente.

endlocal
exit /b 0
