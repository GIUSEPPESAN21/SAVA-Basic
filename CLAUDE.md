# Reglas de este repositorio (SAVA Basic)

SAVA Basic es una **plantilla cerrada e igual para todos los negocios**. Nada de marca, campos, catálogos ni
flujos a la medida de un cliente: eso es SAVA Stock (ver `GIUSEPPESAN21/LaQuinta-Estanco`). Un cambio aquí llega
a todos los clientes de Basic a la vez.

1. Dinero siempre `int` COP (`core.money`). Nada de `float`.
2. Cortes de día/semana/mes en `America/Bogota` (`core.timeutil`); nunca `datetime.now()` en `core/`.
3. Toda escritura dentro de `Store.transaction()`; si algo falla no queda nada a medias.
4. Stock = Σ `movimientos`; nunca negativo; cada cambio deja una fila de movimiento.
5. Texto libre por `core.textos.limpiar()` antes de guardar.
6. `core/` sin Streamlit, con pruebas (cobertura ≥ 85 %); `views/` solo interfaz; `ruff check .` limpio.
7. Estilo con `.streamlit/config.toml` (identidad oficial de la web: Inter, azul #2563EB, tinta #0F172A) y el CSS
   mínimo de `views/ui.py` (solo selectores `data-testid` y clases propias `.sb-*`); nunca `.st-emotion-cache-*`.
8. Secretos solo en `st.secrets`; nunca datos reales, tokens ni precios del plan en el repositorio (es público).
9. SAVA no emite factura electrónica DIAN.
10. Rapidez: cálculos de pantalla con `store.memo()` (por versión de la base), pantallas interactivas en `st.fragment`,
    archivos pesados (PDF, Excel) con `download_button(data=callable)`.
11. Base congelada compartida con las demás apps de SAVA: `core/money.py`, `core/timeutil.py`, `core/storage.py`,
    `core/textos.py`. No cambiarla sin pedirlo.
12. Datos de SAVA (empresa, CEO, contacto, planes, servicios, clientes autorizados) solo en `core/sava.py`.
    Sin precios: la cotización va por WhatsApp.
13. Toda pantalla lleva el botón de soporte por WhatsApp (`soporte_flotante`) y el pie de SAVA (`pie_sava`);
    cualquier error inesperado muestra el enlace para reportarlo. Regla para todos los programas de SAVA.
