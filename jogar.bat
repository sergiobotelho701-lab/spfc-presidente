@echo off
chcp 65001 >nul
title Presidente Tricolor - SPFC (v9.2.1)
cd /d "%~dp0"

echo ========================================================
echo   PRESIDENTE TRICOLOR - SAO PAULO FC (v9.2.1)
echo ========================================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo [ERRO] Python nao encontrado no PATH do Windows.
    echo Instale o Python 3.11+ marcando "Add Python to PATH".
    pause
    exit /b 1
)

python --version
python -c "import flask" >nul 2>nul
if errorlevel 1 (
    echo Instalando dependencia Flask...
    python -m pip install -q -r requirements.txt
    if errorlevel 1 (
        echo [ERRO] Falha ao instalar requirements.txt.
        pause
        exit /b 1
    )
)

echo.
echo Iniciando servidor em http://127.0.0.1:5000 ...
echo Feche esta janela para encerrar o jogo.
echo.
start "" cmd /c "timeout /t 2 /nobreak >nul && start http://127.0.0.1:5000"
python app.py
if errorlevel 1 (
    echo.
    echo [ERRO] O servidor foi encerrado com erro.
    pause
)
