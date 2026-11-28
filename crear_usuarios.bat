@echo off
chcp 65001 > nul
title HU-CHECK UTS - Crear docentes y estudiantes

REM Crea cuentas de docente y estudiante SIN proyectos en la base configurada en backend\.env
REM (la base local de desarrollo). La logica esta en backend\scripts\crear_usuarios.py.

cd /d "%~dp0backend"
if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] No se encontro el entorno virtual en backend\.venv
    echo Cree el entorno e instale las dependencias antes de usar este script.
    pause
    exit /b 1
)
set PYTHONPATH=.

:menu
echo.
echo ============================================================
echo      HU-CHECK UTS - Crear docentes y estudiantes
echo      (sin proyectos ni historias)
echo ============================================================
echo   1. Cargar las 16 cuentas demo (4 docentes y 12 estudiantes)
echo   2. Crear un docente
echo   3. Crear un estudiante
echo   4. Salir
echo ============================================================
set "opcion="
set /p opcion="Elija una opcion (1-4): "
REM Enter vacio (o fin de la entrada) sale del menu en vez de repetirlo sin fin
if not defined opcion goto fin

if "%opcion%"=="1" (
    .venv\Scripts\python.exe scripts\crear_usuarios.py demo
    goto menu
)
if "%opcion%"=="2" (
    .venv\Scripts\python.exe scripts\crear_usuarios.py docente
    goto menu
)
if "%opcion%"=="3" (
    .venv\Scripts\python.exe scripts\crear_usuarios.py estudiante
    goto menu
)
if "%opcion%"=="4" goto fin
echo Opcion no valida.
goto menu

:fin
cd /d "%~dp0"
