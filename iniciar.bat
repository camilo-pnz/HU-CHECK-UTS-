@echo off
chcp 65001 > nul
title HU-CHECK UTS - Lanzador de Servidores

echo ============================================================
echo           HU-CHECK UTS - DESARROLLO LOCAL (SIN DOCKER)
echo ============================================================
echo.

cd /d "%~dp0"

echo [1/4] Verificando servicio de PostgreSQL en Windows...
REM Intenta iniciar el servicio local de PostgreSQL si estuviera detenido
net start postgresql-x64-18 >nul 2>&1
if %ERRORLEVEL% equ 0 (
    echo   -> Servicio postgresql-x64-18 iniciado correctamente.
) else (
    net start postgresql >nul 2>&1
    if %ERRORLEVEL% equ 0 (
        echo   -> Servicio postgresql iniciado correctamente.
    ) else (
        echo   -> Validando conexion a PostgreSQL en el puerto 5432...
    )
)

echo.
echo [2/4] Verificando / creando base de datos 'hucheck_db' en PostgreSQL...
set PGPASSWORD=postgres
set PG_BIN=C:\Program Files\PostgreSQL\18\bin
if exist "%PG_BIN%\createdb.exe" (
    "%PG_BIN%\createdb.exe" -U postgres -h 127.0.0.1 -p 5432 hucheck_db >nul 2>&1
    if %ERRORLEVEL% equ 0 (
        echo   -> Base de datos 'hucheck_db' creada en PostgreSQL.
    ) else (
        echo   -> Base de datos 'hucheck_db' ya existe.
    )
) else (
    createdb -U postgres -h 127.0.0.1 -p 5432 hucheck_db >nul 2>&1
)

echo.
echo [3/4] Ejecutando migraciones de base de datos segun documentacion...
echo Comandos: cd backend ^&^& alembic upgrade head
cd /d "%~dp0backend"
call .venv\Scripts\activate.bat
set PYTHONPATH=.
call alembic upgrade head
if %ERRORLEVEL% neq 0 (
    echo.
    echo [ADVERTENCIA] Fallo al aplicar migraciones Alembic directamente.
    echo Inicializando solo el esquema, sin datos de ejemplo...
    ..\backend\.venv\Scripts\python.exe -c "from app.db.session import init_db; init_db()"
)
REM Ya no se siembran las cuentas demo en cada arranque. Para cargarlas a mano:
REM   cd backend ^&^& python seed_dev.py
cd /d "%~dp0"

echo.
echo [4/4] Lanzando Backend y Frontend segun documentacion...
echo   Backend  -^> cd backend ^&^& uvicorn app.main:app --reload (Puerto 8000)
echo   Frontend -^> cd frontend ^&^& npm run dev (Puerto 5173)
echo.

start "HU-CHECK UTS - Backend API" cmd /k "title Backend API (Puerto 8000) && cd /d "%~dp0backend" && call .venv\Scripts\activate.bat && set PYTHONPATH=.&& uvicorn app.main:app --reload"

start "HU-CHECK UTS - Frontend Web" cmd /k "title Frontend Vite (Puerto 5173) && cd /d "%~dp0frontend" && npm run dev"

echo ============================================================
echo           SERVICIOS INICIADOS CON EXITO
echo ============================================================
echo.
echo Accesos disponibles:
echo    Frontend  -^>  http://localhost:5173
echo    Backend   -^>  http://localhost:8000
echo    API Docs  -^>  http://localhost:8000/docs (Swagger UI)
echo                   http://localhost:8000/redoc (ReDoc)
echo.
echo Las cuentas demo ya no se crean al arrancar.
echo    Para cargarlas a mano: cd backend y ejecute python seed_dev.py
echo    (contrasena de las cuentas demo: postgres)
echo.
echo ============================================================
echo Deja abiertas las dos ventanas que se acaban de abrir para
echo mantener los servidores activos durante tus pruebas.
echo ============================================================
echo.
pause
