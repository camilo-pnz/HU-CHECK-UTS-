# Despliegue — Azure for Students + Neon

HU-CHECK UTS se publica sin tarjeta de crédito con tres servicios:

| Servicio | Para qué | Costo |
|---|---|---|
| **GitHub Actions** | Compila la imagen Docker y la publica en GitHub Container Registry (GHCR) | Gratis (repositorio público) |
| **Azure App Service** (Linux, plan B1) | Ejecuta la aplicación en una URL pública con HTTPS | Se descuenta del crédito de Azure for Students (unos US$0,45 por día) |
| **Neon** | Base de datos PostgreSQL permanente | Gratis (0,5 GB) |

La imagen (`Dockerfile` de la raíz) compila el frontend, instala el backend con los modelos de
spaCy y Sentence Transformers, aplica las migraciones al arrancar y sirve todo en el puerto 7860.
Cada push a `main` vuelve a compilarla (`.github/workflows/imagen.yml`).

> Hugging Face Spaces ya no ofrece Docker en el plan gratuito, y los planes gratis de 512 MB
> (por ejemplo, Render) no alcanzan: el backend usa unos 530 MB de RAM.

---

## 1. Neon (base de datos)

1. Entre a <https://neon.tech> y cree el proyecto `hu-check-uts`.
2. En **Connect**: branch `production`, base `neondb`, rol `neondb_owner` y **Connection pooling
   desactivado**.
3. Copie la cadena `postgresql://…?sslmode=require`. No la comparta ni la suba a un repositorio.

## 2. Imagen en GitHub

1. Cada push a `main` ejecuta el workflow **Imagen Docker** (pestaña **Actions**). La primera vez
   tarda unos 15 minutos.
2. Cuando termine, en el perfil de GitHub abra **Packages → hu-check-uts → Package settings →
   Change visibility → Public**. Así Azure la descarga sin credenciales.

La imagen queda en `ghcr.io/camilo-pnz/hu-check-uts:latest`. El nombre sale del repositorio en
minúsculas y sin el guion final, porque Docker no acepta nombres que terminen en guion.

## 3. Azure App Service

1. Entre a <https://portal.azure.com> con la cuenta de Azure for Students.
2. **Crear un recurso → Aplicación web** y complete:
   - **Suscripción:** Azure for Students
   - **Grupo de recursos:** nuevo, `hu-check-uts`
   - **Nombre:** `hu-check-uts` (define la URL `https://hu-check-uts.azurewebsites.net`; si está
     ocupado, agregue un sufijo)
   - **Publicar:** Contenedor
   - **Sistema operativo:** Linux
   - **Región:** una permitida por la suscripción (por ejemplo, *East US* o *Brazil South*)
   - **Plan de precios:** **Básico B1** (1,75 GB de RAM). No elija F1: no alcanza la memoria.
3. Pestaña **Contenedor**:
   - **Origen de la imagen:** Otros registros de contenedor
   - **Tipo de acceso:** Público
   - **URL del servidor del registro:** `https://ghcr.io`
   - **Imagen y etiqueta:** `camilo-pnz/hu-check-uts:latest`
4. **Revisar y crear → Crear.**
5. En el recurso creado: **Configuración → Variables de entorno → Configuración de la aplicación**
   y agregue:

   | Nombre | Valor |
   |---|---|
   | `WEBSITES_PORT` | `7860` |
   | `DATABASE_URL` | La cadena de conexión de Neon |
   | `SECRET_KEY` | Una clave aleatoria de 64 caracteres (comando abajo) |
   | `DOCENTE_INVITE_CODE` | Un código inventado, solo para docentes |
   | `WEBSITES_CONTAINER_START_TIME_LIMIT` | `600` (el primer arranque carga los modelos) |

   Para generar `SECRET_KEY` en PowerShell:

   ```powershell
   -join ((48..57) + (65..90) + (97..122) | Get-Random -Count 64 | ForEach-Object {[char]$_})
   ```

6. **Aplicar → Confirmar.** La app se reinicia sola.
7. En **Configuración → Configuración general**, active **Siempre activo** (*Always On*) para que no
   se duerma.
8. Revise el arranque en **Supervisión → Secuencia de registro** (*Log stream*). Cuando aparezca
   `Uvicorn running on http://0.0.0.0:7860`, abra `https://<nombre>.azurewebsites.net`.

## 4. Actualizar la aplicación

1. Suba los cambios a `main`; GitHub Actions publica la nueva imagen.
2. En Azure: **Información general → Reiniciar**. App Service descarga la imagen `latest`.

## 5. Respaldo y recuperación de la base de datos

La base vive en Neon, aparte del contenedor: reiniciar o volver a desplegar la app **no** borra
datos. Aun así conviene sacar copias, sobre todo antes de cambiar el esquema o al cerrar el
periodo académico.

**Requisitos:** el cliente de PostgreSQL (`pg_dump` y `pg_restore`) en la versión del servidor o
una más nueva. En Windows viene con el instalador de PostgreSQL; si no está en el `PATH`, defina
`PG_BIN` con su carpeta, por ejemplo `C:\Program Files\PostgreSQL\18\bin`.

### Sacar una copia

Desde `backend/`, con `DATABASE_URL` apuntando a la base (la de Neon o la local):

```powershell
python scripts/respaldo_bd.py respaldar
```

Crea `hucheck_AAAAMMDD_HHMM.dump`, una copia completa y comprimida (formato personalizado de
`pg_dump`). Guárdela fuera del repositorio: contiene datos de los usuarios.

### Restaurar

1. Cree una base **vacía** (en Neon: *Databases → New database*; en local: `CREATE DATABASE`).
2. Restaure la copia en ella:

   ```powershell
   python scripts/respaldo_bd.py restaurar hucheck_AAAAMMDD_HHMM.dump "postgresql://usuario:clave@servidor/base_nueva?sslmode=require"
   ```

   El script se niega a restaurar sobre una base con tablas, para no mezclar datos.
3. Compruebe que la copia quedó completa (cuenta las filas de cada tabla en las dos bases):

   ```powershell
   python scripts/respaldo_bd.py comparar "<url de origen>" "<url de la base nueva>"
   ```

4. En Azure, cambie `DATABASE_URL` a la base nueva y reinicie la app.

### Recuperación sin copia propia

Neon guarda un historial de cambios que permite volver la rama a un momento anterior
(*Branches → Restore*). La ventana de tiempo depende del plan; para el plan gratuito es corta, así
que no reemplaza las copias periódicas.

### Ensayo realizado (Sprint 10)

El procedimiento se ensayó contra la base PostgreSQL local: respaldo (60 KB, 1,6 s), restauración
en una base nueva (1,8 s) y comparación de las 14 tablas, con el mismo número de filas en todas.

## 6. Al terminar

Para no gastar crédito, elimine el **grupo de recursos** `hu-check-uts` en el portal de Azure. La
base de datos de Neon se conserva aparte.

## Configuración que trae la imagen

| Variable | Valor | Motivo |
|---|---|---|
| `ENVIRONMENT` | `production` | Exige secretos reales y apaga el modo demo (sin cuentas de prueba) |
| `FRONTEND_DIR` | `/home/user/app/frontend_dist` | El backend sirve la interfaz compilada |
| `FRAME_ANCESTORS` | `'none'` | La app no se puede incrustar en otros sitios |
| `TRUSTED_PROXIES` | Redes privadas e internas | Lee la IP real del visitante detrás del proxy de Azure |
| `RATE_LIMIT_MAX_REQUESTS` | `600` | Un salón entero puede compartir la IP pública de la universidad |
| `LLM_PROVIDER` | `heuristic` | El asistente usa el respaldo sin conexión (sin claves de IA externas) |

En producción, si la base de datos no responde al arrancar, el contenedor se detiene con un error
en lugar de usar SQLite, que se perdería al reiniciar.

## Uso por estudiantes y docentes

- **Docentes primero:** se registran eligiendo el rol *Docente* e ingresando el
  `DOCENTE_INVITE_CODE`. Los proyectos creados antes de que haya docentes quedan sin docente y
  deben tomarse con **Tomar este proyecto**.
- **Estudiantes:** se registran con **Crear cuenta**.
- El comando oculto de cuentas de prueba (Ctrl + Alt + -) **no funciona** en este despliegue.
- El punto de la barra superior debe verse **verde**; si está rojo, revise `DATABASE_URL` y la
  secuencia de registro.
