# Reglas de este repositorio (SAVA Basic)

SAVA Basic es una **plantilla cerrada e igual para todos los negocios**: mismas pantallas, mismas funciones. Lo
único que cambia de un cliente a otro es el **color y el logo**, y son datos (pantalla «Negocios»), no código.
Campos, catálogos o flujos a la medida son SAVA Stock. Un cambio aquí llega
a todos los clientes de Basic a la vez.

1. Dinero siempre `int` COP (`core.money`). Nada de `float`.
2. Cortes de día/semana/mes en `America/Bogota` (`core.timeutil`); nunca `datetime.now()` en `core/`.
3. Toda escritura dentro de `Store.transaction()`; si algo falla no queda nada a medias.
4. Stock = Σ `movimientos`; nunca negativo; cada cambio deja una fila de movimiento.
5. Texto libre por `core.textos.limpiar()` antes de guardar.
6. `core/` sin Streamlit, con pruebas (cobertura ≥ 85 %); `views/` solo interfaz; `ruff check .` limpio.
7. Estilo con `.streamlit/config.toml` (identidad oficial de SAVA, no se cambia por un cliente) y el CSS de `views/ui.py`
   con las variables `--sb-*` que arma `core/paleta.py`. Ningún color fijo en las pantallas; nunca `.st-emotion-cache-*`.
8. Secretos solo en `st.secrets`; nunca datos reales, tokens ni precios del plan en el repositorio (es público).
9. SAVA no emite factura electrónica DIAN.
10. Rapidez: cálculos de pantalla con `store.memo()` (por versión de la base), pantallas interactivas en `st.fragment`,
    archivos pesados (PDF, Excel) con `download_button(data=callable)`.
11. Base congelada compartida con las demás apps de SAVA: `core/money.py`, `core/timeutil.py`, `core/storage.py`,
    `core/textos.py`. No cambiarla sin pedirlo. (`core/storage.py` cambió a pedido dos veces: `Store(intervalo_minimo=)` y los
    reintentos seguros de la rama de seguridad de dic-2026.)
12. Datos de SAVA (empresa, CEO, contacto, planes, servicios, clientes autorizados) solo en `core/sava.py`.
    Sin precios: la cotización va por WhatsApp.
13. Toda pantalla lleva el botón de soporte por WhatsApp (`soporte_flotante`) y el pie de SAVA (`pie_sava`);
    cualquier error inesperado muestra el enlace para reportarlo. Regla para todos los programas de SAVA.
14. Varios negocios, un solo repositorio de código: `?n=<enlace>` elige el negocio (`core/tenants.py`). Cada negocio
    escribe **solo** bajo `negocios/<enlace>/` del repositorio de datos; jamás en `SAVA_BASIC_DB.xlsx` ni en la
    carpeta de otro negocio. Máximo 3 negocios por repositorio de datos.
15. Un negocio de `?n=` se guarda partido por mes (`core/particionado.py`): `catalogo.xlsx` + `operacion/AAAA-MM.xlsx`.
    El `Store` sigue viendo un libro entero; nunca leer ni escribir esos archivos sin pasar por `BackendParticionado`.
16. Tope de guardados: `GUARDADO_INTERVALO_S` (30 s). No subir cada cambio por separado ni quitar el tope sin pedirlo.
17. Nunca crear un repositorio por cliente. Un cliente nuevo = una fila en el registro (pantalla «Negocios»).
18. **Sin tablas tipo Excel** en pantalla (`st.dataframe`, `st.data_editor`, `st.table`): se usan las tarjetas y listas
    de `views/tarjetas.py`. Una prueba lo exige. Excel sigue existiendo solo para descargar o cargar archivos.
19. **La clave nunca se muestra en la portada**, tampoco en las demos: la escribe quien hace la demostración. Ni la clave
    ni la regla para armarla van en el código, las pruebas o la documentación (el repo es público).
20. Una base que no se pudo leer nunca se trata como vacía: se levanta `BaseNoDisponibleError` y no se guarda encima.

## Cuando Joseph diga… (pasos exactos en `docs/ARQUITECTURA_MULTINEGOCIO.md`)

| Instrucción | Qué hacer |
|---|---|
| «Crea el negocio X» | Pantalla «Negocios» (`?admin=1`); no editar código. Entregar enlace y clave una sola vez. |
| «¿Cuánto espacio/solicitudes llevamos?» | `python scripts/medir_almacenamiento.py` y la receta 5 de la guía. |
| «Ya son más de 3 negocios» | Receta 6: segundo repositorio de datos + segundo token, mismo código. |
| «Ponle el color y el logo a X» | Pantalla «Negocios» → el negocio → «Guardar color y logo». No se edita código. |
| «Pausa / reactiva a X» | Pantalla «Negocios» → el negocio → «Pausar el programa». Los datos se conservan. |
| «Entrega al cliente (mes 6)» | Receta 8. |
