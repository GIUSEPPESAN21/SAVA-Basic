# SAVA Basic · Inventario y ventas

**▶ Abrir la demo en línea: [sava-basic.streamlit.app](https://sava-basic.streamlit.app)** · Clave de la demo: la que muestra la pantalla de acceso.

Programa de inventario y ventas **estándar** de **SAVA Software** para cualquier comercio pequeño
(miscelánea, tienda, papelería, minimercado, droguería, tienda de ropa o accesorios…). Es el mismo
programa para todos los negocios: cada negocio escribe su nombre y datos en **Ajustes** y carga sus
productos con la plantilla de Excel.

> SAVA no emite factura electrónica DIAN. El programa trabaja junto al facturador que use el negocio;
> el recibo que genera es un comprobante interno.

## Qué hace

| Pantalla | Para qué sirve |
|---|---|
| **Hoy** | Ventas del día frente al mismo día de la semana pasada, efectivo, alertas de stock y qué pedir. |
| **Vender** | Venta rápida con lector de código de barras o búsqueda, por unidad o por paquete (si el producto lo tiene), descuento, efectivo con cambio, Nequi, Daviplata, transferencia o datáfono, y recibo por WhatsApp. |
| **Inventario** | Existencias con estado (OK, bajo mínimo, agotado), pedido sugerido, entradas de mercancía con costo promedio, ajustes por conteo, crear y editar productos, y carga masiva desde una plantilla de Excel. |
| **Ventas** | Historial por fechas y medio de pago, detalle, reenvío del recibo y anulación con motivo (devuelve el stock). |
| **Cuadre de caja** | Cierre diario: base + ventas en efectivo frente a lo contado, con historial. |
| **Reportes** | Indicadores, ventas por día, por hora, por categoría y por producto, resumen automático e informe en PDF. |
| **Ajustes** | Datos del negocio, respaldo en Excel, modo demostración y paso a datos reales. |
| **Conozca SAVA** | Quiénes somos, fundador y CEO, planes, servicios, negocios que confían en SAVA y contacto. |

En **todas** las pantallas hay un botón verde **«¿Algo falló? Escríbenos»** que abre el WhatsApp de SAVA con el
mensaje ya escrito (programa, negocio y pantalla). Si una pantalla falla, el programa lo dice con un mensaje
amable y ofrece reportarlo por WhatsApp con el detalle del error.

Un solo acceso con clave. No incluye (son de SAVA Stock o de la licencia): marca propia del negocio,
campos o catálogos a la medida, usuarios por rol ni resumen con IA.

## Arquitectura

Dos repositorios, igual que las demás apps de SAVA:

- **`SAVA-Basic`** (este, público): código, interfaz y pruebas. Sin datos ni secretos.
- **`SAVA-Basic-Database`** (privado): solo el libro `SAVA_BASIC_DB.xlsx`. La app lo lee y escribe con la
  API de contenidos de GitHub y un token guardado en `st.secrets`.

```
app.py          # solo enrutado, acceso y menú
views/          # una pantalla por archivo (solo interfaz)
core/           # lógica de negocio pura y probada, sin Streamlit
  storage.py    # libro SAVA_BASIC_DB.xlsx en un repo privado de GitHub (control por sha, guardado en segundo plano)
  schema.py     # hojas y columnas de la base
  inventario.py # productos, stock = Σ movimientos, entradas, ajustes, pedido sugerido
  ventas.py     # venta por unidad o paquete, anulación, recibo
  caja.py       # cuadre de caja diario
  analisis.py   # indicadores y resumen automático
  reporte_pdf.py
  catalogo.py   # plantilla de carga masiva y catálogo de demostración
  sava.py       # datos oficiales de SAVA Software y enlaces de soporte por WhatsApp
  demo.py       # datos de demostración (ficticios)
  money.py / timeutil.py  # pesos enteros y hora de Bogotá
data/catalogo_demo.csv  # 44 productos genéricos con precios DE EJEMPLO (solo demo)
assets/                 # logos oficiales de SAVA y de clientes autorizados
static/fonts/           # tipografía Inter autoalojada (SIL Open Font License)
```

Reglas: dinero en `int` COP; cortes de día en `America/Bogota`; toda escritura en `store.transaction()`;
el stock es la suma de movimientos y nunca queda negativo; el texto libre se limpia antes de ir a Excel.

## Desarrollo

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
streamlit run app.py          # sin secrets: modo demo en memoria, clave "demo"
ruff check . && pytest -q --cov=core
```

Despliegue y token: ver [DEPLOY.md](DEPLOY.md). Uso diario: ver [MANUAL_USUARIO.md](MANUAL_USUARIO.md).

## SAVA Software

**SAVA Software** · SAVA lleva la tecnología a tu negocio para hacerlo crecer · Buga, Tuluá y Cali (Valle del Cauca, Colombia).
Fundador y CEO: **Joseph Javier Sánchez Acuña**.

- WhatsApp y soporte: [+57 322 207 4527](https://wa.me/573222074527)
- Sitio web: [savasoftware.streamlit.app](https://savasoftware.streamlit.app)
- Instagram: [@savasoftware](https://www.instagram.com/savasoftware) ·
  TikTok: [@sava_tech_ia](https://www.tiktok.com/@sava_tech_ia) ·
  [LinkedIn](https://www.linkedin.com/company/savasoftware/)

© 2026 SAVA Software. Todos los derechos reservados (ver [LICENSE](LICENSE)).
