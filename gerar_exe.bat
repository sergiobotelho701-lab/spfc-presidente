@echo off
chcp 65001 >nul
title Gerar Executavel Windows - Presidente Tricolor v9.5
cd /d "%~dp0"

echo ========================================================
echo   BUILD DESKTOP WINDOWS - PRESIDENTE TRICOLOR v9.5
echo ========================================================
echo.

where node >nul 2>nul
if errorlevel 1 (
    echo [ERRO] Node.js nao encontrado no PATH.
    echo Instale Node.js 20+ em https://nodejs.org
    pause
    exit /b 1
)

where python >nul 2>nul
if errorlevel 1 (
    echo [ERRO] Python nao encontrado no PATH.
    echo Instale Python 3.11+ marcando "Add Python to PATH".
    pause
    exit /b 1
)

if not exist "node_modules" (
    echo Instalando dependencias de build (Electron + electron-builder)...
    call npm install
    if errorlevel 1 (
        echo [ERRO] Falha no npm install.
        pause
        exit /b 1
    )
)

echo Gerando executaveis Windows (.exe) em dist-electron\ ...
call npm run electron:build
if errorlevel 1 (
    echo.
    echo [ERRO] Falha durante o empacotamento.
    pause
    exit /b 1
)

echo.
echo ========================================================
echo   BUILD CONCLUIDO!
echo   Arquivos gerados:
echo   - dist-electron\Presidente Tricolor 9.5.0 Portable.exe
echo   - dist-electron\Presidente Tricolor Setup 9.5.0.exe
echo ========================================================
echo.
pause
