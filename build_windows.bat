@echo off
setlocal EnableExtensions

title Gerar StudioMD Manager para Windows
cd /d "%~dp0"

set "PYTHON_EXE=%~dp0.venv\Scripts\python.exe"
set "APP_NAME=StudioMD Manager"
set "ICON_FILE=%~dp0assets\studiomd.ico"
set "CTK_PATH_FILE=%TEMP%\studiomd_customtkinter_path.txt"

echo.
echo ==========================================
echo   Gerar StudioMD Manager para Windows
echo ==========================================
echo.

if not exist "%~dp0main.py" (
    echo ERRO: main.py nao foi encontrado.
    echo.
    echo Coloque este arquivo na pasta principal
    echo do projeto StudioMD_Manager.
    echo.
    pause
    exit /b 1
)

if not exist "%PYTHON_EXE%" (
    echo ERRO: O ambiente virtual .venv nao foi encontrado.
    echo.
    echo Crie o ambiente executando:
    echo.
    echo     py -m venv .venv
    echo.
    pause
    exit /b 1
)

if not exist "%~dp0requirements-build.txt" (
    echo ERRO: requirements-build.txt nao foi encontrado.
    echo.
    pause
    exit /b 1
)

if not exist "%ICON_FILE%" (
    echo ERRO: O icone nao foi encontrado:
    echo.
    echo     assets\studiomd.ico
    echo.
    pause
    exit /b 1
)

if not exist "%~dp0version_info.txt" (
    echo ERRO: version_info.txt nao foi encontrado.
    echo.
    pause
    exit /b 1
)

echo Verificando ferramentas de compilacao...

"%PYTHON_EXE%" -c "import PyInstaller; import customtkinter; import qrcode; from PIL import Image; from fpdf import FPDF" >nul 2>&1

if errorlevel 1 (
    echo.
    echo Instalando as ferramentas necessarias...
    echo.

    "%PYTHON_EXE%" -m pip install -r "%~dp0requirements-build.txt"

    if errorlevel 1 (
        echo.
        echo ERRO: Nao foi possivel instalar as dependencias.
        echo Verifique sua conexao com a internet.
        echo.
        pause
        exit /b 1
    )
)

echo Dependencias encontradas.
echo Localizando os arquivos do CustomTkinter...

"%PYTHON_EXE%" -c "from pathlib import Path; import customtkinter; print(Path(customtkinter.__file__).resolve().parent)" > "%CTK_PATH_FILE%"

if errorlevel 1 (
    echo.
    echo ERRO: Nao foi possivel localizar o CustomTkinter.
    echo.
    pause
    exit /b 1
)

set /p "CTK_DIR="<"%CTK_PATH_FILE%"
del /q "%CTK_PATH_FILE%" >nul 2>&1

if not defined CTK_DIR (
    echo.
    echo ERRO: O caminho do CustomTkinter esta vazio.
    echo.
    pause
    exit /b 1
)

echo.
echo Criando o aplicativo...
echo Esse processo pode levar alguns minutos.
echo.

"%PYTHON_EXE%" -m PyInstaller ^
    --noconfirm ^
    --clean ^
    --onedir ^
    --windowed ^
    --name "%APP_NAME%" ^
    --icon "%ICON_FILE%" ^
    --version-file "%~dp0version_info.txt" ^
    --add-data "%~dp0assets;assets" ^
    --add-data "%~dp0COMO-ABRIR-O-STUDIOMD.txt;." ^
    --add-data "%CTK_DIR%;customtkinter" ^
    --hidden-import "fpdf" ^
    --hidden-import "qrcode" ^
    "%~dp0main.py"

set "BUILD_EXIT_CODE=%ERRORLEVEL%"

if not "%BUILD_EXIT_CODE%"=="0" (
    echo.
    echo ==========================================
    echo ERRO: Nao foi possivel gerar o aplicativo.
    echo Codigo do erro: %BUILD_EXIT_CODE%
    echo ==========================================
    echo.
    pause
    endlocal
    exit /b %BUILD_EXIT_CODE%
)

set "APP_EXE=%~dp0dist\%APP_NAME%\%APP_NAME%.exe"

if not exist "%APP_EXE%" (
    echo.
    echo ERRO: A compilacao terminou, mas o arquivo
    echo executavel nao foi encontrado.
    echo.
    pause
    exit /b 1
)

echo.
echo ==========================================
echo Aplicativo criado com sucesso!
echo ==========================================
echo.
echo Arquivo principal:
echo.
echo     dist\%APP_NAME%\%APP_NAME%.exe
echo.
echo IMPORTANTE:
echo Para enviar o programa para outro computador,
echo envie a pasta inteira:
echo.
echo     dist\%APP_NAME%
echo.

if exist "%~dp0criar_atalho_area_de_trabalho.bat" (
    echo Atualizando o atalho da Area de Trabalho...
    call "%~dp0criar_atalho_area_de_trabalho.bat" /silent
    echo.
)

if /i not "%~2"=="/noexplorer" explorer.exe /select,"%APP_EXE%"

if /i not "%~1"=="/nopause" pause
endlocal
exit /b 0
