# Despliegue

SAVA Basic usa **un solo repositorio de código** (`SAVA-Basic`, público) para todos los negocios.
Cada negocio tiene **su propia app** en Streamlit Community Cloud y **su propia base privada**.

| Pieza | Dónde vive | Qué contiene |
|---|---|---|
| Código | `GIUSEPPESAN21/SAVA-Basic` (público) | Programa, pruebas, documentación. Sin datos ni secretos. |
| Base de datos | `GIUSEPPESAN21/SAVA-Basic-Database` (privado) | Solo `SAVA_BASIC_DB.xlsx`. La crea la app. |
| Secretos | Streamlit Cloud → App → Settings → Secrets | Clave de acceso y token de GitHub. |

## 1. Repositorio de datos

1. Crear el repositorio **privado** de datos con un README (la rama `main` debe existir).
   - Primera instancia / demo comercial: `GIUSEPPESAN21/SAVA-Basic-Database`.
   - Cada negocio nuevo: un repositorio privado propio, por ejemplo `GIUSEPPESAN21/Basic-<Negocio>-Database`.
     Así un token filtrado solo expone los datos de ese negocio.
2. No hace falta subir nada más: la app crea `SAVA_BASIC_DB.xlsx` la primera vez que guarda algo.

## 2. Crear el token

1. GitHub → Settings → Developer settings → Personal access tokens → **Fine-grained tokens** →
   *Generate new token* (https://github.com/settings/personal-access-tokens/new).
2. Nombre: `sava-basic-<negocio>`. Vencimiento: 1 año (anotar la fecha para renovarlo).
3. Resource owner: `GIUSEPPESAN21`.
4. Repository access: **Only select repositories** → el repositorio de datos de ESE negocio.
5. Permissions → Repository permissions → **Contents: Read and write**.
6. Generar y copiar el token (`github_pat_...`). No se vuelve a mostrar.

## 3. Crear la app en Streamlit Community Cloud

1. https://share.streamlit.io → **Create app** → *Deploy a public app from GitHub*.
2. Repository: `GIUSEPPESAN21/SAVA-Basic`, Branch: `main`, Main file: `app.py`.
3. App URL: `sava-basic` para la demo, o `basic-<negocio>` para cada cliente.
4. Advanced settings → Python 3.12 → **Secrets**: pegar `.streamlit/secrets.toml.example` con los valores reales
   (`APP_PASSWORD`, `GITHUB_TOKEN`, `GITHUB_REPO` del negocio).
5. Deploy. Entrar con la clave, ir a **Hoy** y pulsar *Cargar datos de demostración* si se va a mostrar.

## 3b. Demo pública para posibles clientes

La app `sava-basic` es la demo de SAVA. En sus secrets, además de lo anterior:

```toml
APP_PASSWORD = "<clave de la demo>"
GITHUB_REPO = "GIUSEPPESAN21/SAVA-Basic-Database"
DEMO_PUBLICA = "si"
```

Con `DEMO_PUBLICA = "si"`: la clave **no** se muestra en la portada (la escribe quien hace la demostración), Ajustes y el borrado quedan bloqueados y la
demostración se regenera sola una vez al día (así «Hoy» siempre tiene ventas). **Nunca** poner `DEMO_PUBLICA` en la
app de un cliente.

## 3c. Varios negocios en una app (demos y clientes)

Una sola app de Streamlit atiende a varios negocios. Cada uno se abre con `?n=<enlace>`
(`https://<la-app>.streamlit.app/?n=perfumes-demo`), guarda su base en la carpeta `negocios/<enlace>/` del
repositorio de datos (catálogo + un Excel por mes, ver `docs/ARQUITECTURA_MULTINEGOCIO.md`) y entra con su propia
clave. El registro vive en `negocios/_registro.json` (claves con hash, nunca en texto).
Sin `?n=` la app es el negocio principal de siempre (`SAVA_BASIC_DB.xlsx`, clave `APP_PASSWORD`).

- **Mismo token, bases separadas:** `GITHUB_TOKEN` y `GITHUB_REPO` son los de siempre; cada negocio solo escribe en
  su archivo. Máximo recomendado: 3 negocios por repositorio de datos (la pantalla avisa).
- **Perfumes Demo:** ya existe en `?n=perfumes-demo`, entra con `APP_PASSWORD` y se regenera cada día.
- **Negocios de clientes:** agregue `MASTER_PASSWORD = "<clave maestra>"` a los secrets y entre a la app con
  `?admin=1`; en el menú aparece «Negocios». Allí se crea el negocio (nombre, tipo, color, logo, clave opcional), y el programa
  muestra el enlace y la clave una sola vez.
- **Tope de guardados:** `GUARDADO_INTERVALO_S` (opcional, 30 por defecto) es el mínimo de segundos entre dos
  subidas del mismo negocio. Más alto ahorra solicitudes; `0` sube cada cambio de inmediato.
- **Un negocio por app (alternativa):** `PERFIL_NEGOCIO = "perfumeria"` en los secrets de una app aparte activa el
  catálogo de perfumería y la pantalla del termo sin usar `?n=`.

## 4. Entrega a un negocio

1. Ajustes → *Empezar con datos reales* (borra ventas y movimientos del demo).
2. Ajustes → Datos del negocio: nombre, ciudad, WhatsApp, mensaje del recibo.
3. Inventario → Carga masiva: el negocio llena la plantilla con sus productos.
4. Cambiar `APP_PASSWORD` por una clave del negocio.

Como el código es uno solo, **toda mejora que se fusione en `main` llega a todos los negocios de Basic**.
Correr `ruff check . && pytest -q --cov=core` antes de fusionar.

## Lo que se ve de Streamlit

El programa oculta los íconos de arriba a la derecha (menú, compartir, GitHub). La insignia de perfil abajo a la
derecha y *Manage app* los pone Community Cloud y no se quitan desde el código.

## Suspensión por inactividad

Community Cloud duerme las apps sin visitas. Para negocios con soporte mensual activo, agregar la URL de su app
al robot que mantiene activas las apps de SAVA (`tools/despertar_apps.py` en el repositorio `sava-web`).

## Después de cada actualización

Streamlit Cloud trae el código nuevo, pero puede seguir usando en memoria la versión vieja de los módulos ya
cargados (por ejemplo `core/sava.py`). Después de subir cambios a `main`, abra la app → **Manage app** → **⋮** →
**Reboot app**, y revise la pantalla de acceso y una pantalla interna.
