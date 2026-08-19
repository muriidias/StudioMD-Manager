@echo off
setlocal EnableExtensions

title Instalar StudioMD Manager
cd /d "%~dp0"

echo.
echo ==========================================
echo       Instalacao do StudioMD Manager
echo ==========================================
echo.

if not exist "%~dp0main.py" (
    echo ERRO: main.py nao foi encontrado.
    echo Coloque este instalador na pasta principal do projeto.
    echo.
    pause
    exit /b 1
)

if not exist "%~dp0requirements.txt" (
    echo ERRO: requirements.txt nao foi encontrado.
    echo.
    pause
    exit /b 1
)

set "BASE_PYTHON="

where py >nul 2>&1
if not errorlevel 1 (
    set "BASE_PYTHON=py"
    goto python_found
)

where python >nul 2>&1
if not errorlevel 1 (
    set "BASE_PYTHON=python"
    goto python_found
)

echo ERRO: Python nao foi encontrado.
echo Instale o Python e marque a opcao Add Python to PATH.
echo.
pause
exit /b 1

:python_found
set "VENV_PYTHON=%~dp0.venv\Scripts\python.exe"

if not exist "%VENV_PYTHON%" (
    echo Criando o ambiente do StudioMD Manager...
    "%BASE_PYTHON%" -m venv "%~dp0.venv"

    if errorlevel 1 (
        echo.
        echo ERRO: Nao foi possivel criar o ambiente.
        echo.
        pause
        exit /b 1
    )
)

echo.
echo Atualizando o instalador de bibliotecas...
"%VENV_PYTHON%" -m pip install --upgrade pip

if errorlevel 1 (
    echo.
    echo ERRO: Nao foi possivel atualizar o pip.
    echo.
    pause
    exit /b 1
)

echo.
echo Instalando as bibliotecas do StudioMD Manager...
"%VENV_PYTHON%" -m pip install -r "%~dp0requirements.txt"

if errorlevel 1 (
    echo.
    echo ERRO: A instalacao das bibliotecas falhou.
    echo Verifique sua conexao com a internet.
    echo.
    pause
    exit /b 1
)

echo.
echo Conferindo a instalacao...
"%VENV_PYTHON%" -c "import customtkinter; import qrcode; from PIL import Image; from fpdf import FPDF"

if errorlevel 1 (
    echo.
    echo ERRO: Uma ou mais bibliotecas nao foram instaladas.
    echo.
    pause
    exit /b 1
)

echo.
echo ==========================================
echo       Instalacao concluida!
echo ==========================================
echo.
echo O StudioMD Manager esta pronto para abrir.
echo.

if exist "%~dp0criar_atalho_area_de_trabalho.bat" (
    echo Criando o atalho na Area de Trabalho...
    call "%~dp0criar_atalho_area_de_trabalho.bat" /silent

    if errorlevel 1 (
        echo AVISO: A instalacao terminou, mas o atalho nao foi criado.
        echo Voce pode tentar novamente pelo arquivo:
        echo criar_atalho_area_de_trabalho.bat
        echo.
    )
)

pause

if exist "%~dp0run.bat" (
    call "%~dp0run.bat"
) else (
    "%VENV_PYTHON%" "%~dp0main.py"
)

endlocal
exit /b 0
