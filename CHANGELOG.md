# Cambios

## Tarjeta de SAVA integrada al programa · 1-ene-2027
- La tarjeta «Hecho por SAVA Software» toma fondo, borde, letra y botones de la paleta del programa y es más discreta. Ya no
  lleva grafito, verde de WhatsApp ni degradado de Instagram fijos. El logo va en negro sobre claro y en blanco sobre oscuro.

## La sesión se conserva al recargar · 2027-01-01
- En la nube, al recargar la página se volvía a pedir la clave: Streamlit Community Cloud no le pasa la cookie a la app. Ahora
  la lee el navegador (`views/ficha_navegador.py`) y el servidor la valida con la misma firma. «Salir» la sigue anulando.

## Marca del cliente en su programa · 2027-01-01
- En el enlace de cada cliente, la entrada, el menú y los encabezados llevan su logo (o sus iniciales), su nombre y su
  color. SAVA aparece solo en la tarjeta del pie. Las demos de SAVA siguen igual (`views/marca_cliente.py`).

## Datos de SAVA al día · 2027-01-01
- TikTok (@sava_soft) y YouTube (@savasoftware) llevan a las cuentas vigentes.
- SAVA NFC se presenta como chip con página web y pago Bre-B, sin reseñas de Google.
- Los planes dicen lo mismo en todos los programas: el color y el logo del negocio también vienen en Basic.

## Lema en la portada · 1-ene-2027
- La portada de acceso y «Conoce SAVA» muestran el lema «SAVA Lleva La Tecnología A Tu Negocio Para Hacerlo Crecer» en
  lugar de la frase anterior. Los botones y mensajes dicen «visita gratis». Una prueba impide que vuelvan los textos viejos.

## Próxima versión · sesión de 12 horas
- **La sesión dura 12 horas** desde que se ingresa la clave y ya no se pierde al recargar la página, cerrar la pestaña o
  perder la conexión un momento: queda una ficha firmada en una cookie del navegador, una por negocio (detalle en
  `SECURITY.md`). Pasadas las 12 horas sale un aviso y a la media hora se pide la clave otra vez.
- «Salir» cierra la sesión también en el servidor y borra la cookie. Cambiar la clave de un negocio cierra todas sus
  sesiones. La ficha de un negocio no abre otro.
- La portada dice «la sesión queda abierta 12 horas en este equipo». Antes: se cerraba a las 10 horas sin uso y con
  cualquier recarga.

## 0.9.0 · 27-dic-2026
- **«Cambio guardado» en cada guardado**: venta, entrada, ajuste, toma de inventario, precios, productos, caja y ajustes
  dejan un aviso corto («Cambio guardado · Venta registrada»). Sale aunque la pantalla se recargue justo después de
  guardar (antes ese aviso se perdía) y nunca dos veces.
- **Conexión más firme con la base**: las lecturas a GitHub se reintentan solas ante un corte de red o GitHub caído un
  momento. Si la conexión se cae o vuelve, el programa lo avisa una sola vez.
- **Escanear para elegir el producto** en Entrada de mercancía, Ajuste por conteo y Editar producto, y para buscar en
  Existencias: sin buscarlo a mano en la lista.
- El escáner lee también etiquetas Code 128 con números de 8, 12, 13 o 14 dígitos (antes las rechazaba si no tenían el
  dígito de control de un EAN).
- Vender: arriba de los productos sale lo que lleva la cuenta (productos y total). En el celular la cuenta queda abajo.

## 0.8.0 · 26-dic-2026
- **Escáner con la cámara del celular** (sin IA, sin lector): en Vender e Inventario. Lee EAN-13, EAN-8, UPC-A, UPC-E y
  Code 128 en el mismo celular (lector nativo del navegador o @zxing/library 0.23.0, Apache-2.0, copiado en el repositorio)
  y solo envía el número. Plan B: foto del código leída con zxing-cpp; plan C: escribirlo.
- **Crear producto con código de barras** (Inventario): si el código ya existe abre el producto; si no, sugiere nombre,
  presentación y categoría con Open Food Facts (solo se envía el código; 15 consultas/min; crédito ODbL). Nunca impide
  guardar si no lo encuentra.
- **Venta por kilo**: productos con «Se vende: Por kilo» (precio y costo por kilo, stock en gramos). Pesaje en Vender,
  total = precio por kilo × gramos ÷ 1000 redondeado mitad arriba, solo con enteros. Recibos, reportes, PDF y pedido
  muestran «1,25 kg».
- **Códigos de balanza GS1 Colombia**: 24/29 traen el peso en gramos y 25/26/27 el precio; al escanearlos el producto entra
  con ese peso o precio.
- Códigos con dígito de control GS1 revisado; el mismo producto se reconoce como UPC-A o EAN-13.
- Bases viejas sin la columna `unidad_venta` siguen cargando (todo queda «por unidad»). La plantilla de carga masiva trae
  la columna opcional `unidad_venta`.
- Nuevos módulos iguales en Stock y Basic: `core/codigos.py`, `core/kilo.py`, `core/escaneo.py`, `core/openfoodfacts.py`,
  `core/foto_codigo.py`, `views/escaner.py` y `views/escaner_web/`.

## Colores y tarjeta de SAVA · 2026-12-22
- Colores de SAVA: grafito y un solo azul oscuro (#1D4ED8), sin azules claros. Los colores y el logo de cada negocio no cambian.
- Tarjeta de SAVA nueva: logo oficial en blanco, nombre, lema y botones de WhatsApp e Instagram, con una franja del color del negocio.

## 0.7.0 · 2026-12-22
- **Datos:** con varios negocios en el mismo repositorio, GitHub rechaza los guardados que chocan (409). Ahora se
  reintentan sin pisar nada; un token vencido, un repositorio que no se ve o un mes ilegible se avisan en vez de abrir
  una base vacía o incompleta; al apagarse el servidor se sube lo pendiente.
- **Acceso:** la clave nunca se muestra en la portada, tampoco en las demos. El bloqueo por claves malas es por
  navegador (no deja afuera a todo el negocio), la sesión vence a las 10 horas sin uso o al cambiar la clave, y las
  claves nuevas se guardan con PBKDF2 de 600.000 vueltas (las anteriores siguen sirviendo).
- **Color y logo por negocio** desde «Negocios», sin tocar código. También pausar y reactivar un negocio.
- **Tarjetas y listas en lugar de tablas** en todas las pantallas, como en Estanco La Quinta.
- Con ventas reales ya no se pueden cargar datos de demostración encima, y empezar de cero pide escribir el nombre.

## 0.6.0 · 2026-12-20
- Cada negocio guarda su base partida por mes: `negocios/<enlace>/catalogo.xlsx` (productos y configuración) y
  `negocios/<enlace>/operacion/AAAA-MM.xlsx` (movimientos, ventas, ítems y cierres del mes). Cada guardado sube
  solo los archivos que cambiaron (por huella de contenido), así que el peso de un guardado deja de crecer con el
  historial. Un negocio que aún tenga `negocios/<enlace>.xlsx` se lee igual y se parte en su primer guardado.
  El negocio principal (`SAVA_BASIC_DB.xlsx`) y la app de un solo negocio no cambian.
- Tope de guardados por hora: el primer guardado tras un rato sin cambios sube de inmediato y los siguientes se
  agrupan hasta cumplir `GUARDADO_INTERVALO_S` (30 s por defecto, secret opcional; `0` = como antes). Con 30 s un
  negocio hace como máximo 120 subidas por hora. «Salir» no espera el intervalo.
- `core/storage.py` (archivo congelado) cambió a pedido de Joseph: `Store(intervalo_minimo=...)`. El resto de su
  comportamiento es el mismo.
- `scripts/medir_almacenamiento.py`: mide con el código real cuánto escribe cada modelo (libro único vs. partido).
- Guía para trabajar en el repo: `docs/ARQUITECTURA_MULTINEGOCIO.md` y reglas nuevas en `CLAUDE.md`.

## 0.5.0 · 2026-12-20
- Varios negocios en una misma app: `?n=<enlace>` abre el negocio y cada uno guarda su base en
  `negocios/<enlace>.xlsx` del repositorio de datos, con su propia clave (cifrada con PBKDF2). Un negocio solo
  escribe en su propio archivo, así que el token de Basic sirve para todos sin tocar `SAVA_BASIC_DB.xlsx`.
- «Perfumes Demo» existe siempre en `?n=perfumes-demo` (entra con la clave compartida `APP_PASSWORD`).
- Pantalla «Negocios» (solo SAVA, con `MASTER_PASSWORD`): crea negocios, entrega enlace y clave una sola vez,
  cambia claves y avisa al pasar de 3 negocios por repositorio. Sin `?n=` la app funciona exactamente como antes.

## 0.4.0 · 2026-12-20
- Demo «Perfumes Demo» para perfumerías. Se activa con `PERFIL_NEGOCIO = "perfumeria"` en los secrets: catálogo
  ficticio de perfumería (lociones de la casa en 88 y 44 ml, perfumes, cuerpo y hogar, estuches) y ventas
  simuladas propias del negocio. Sin ese secreto el programa y su demo siguen siendo los generales.
- Pantalla «Rendimiento del termo» (solo con el perfil de perfumería): un termo de 440 ml rinde 5 frascos de
  88 ml o 10 de 44 ml. Calcula costo por frasco (esencia + envase), utilidad, merma, mezcla de tamaños y pasa los
  frascos al inventario como entrada.
- Paleta ciruela y dorado para toda la app, la portada y el PDF (antes azul SAVA).

## 0.3.0 · 2026-12-12
- Marca «Plan SAVA Basic» en la barra lateral.
- Vender avisa cuando la cuenta pide más de lo que hay y no deja cobrar hasta corregirlo.
- «Salir» espera a que terminen de subir los cambios a la nube antes de cerrar la sesión.
- Indicador de guardado con la hora de Colombia («Todo guardado en la nube · 3:49 a. m.»).
- En Inventario y Reportes, un recuadro plegable muestra lo que suma SAVA Stock (sin precios, contacto por
  WhatsApp). La página Conozca SAVA incluye las funciones nuevas de Stock en la tabla comparativa.

## 0.2.0 · 2026-12-08
- Identidad oficial de SAVA Software (la misma del sitio web): tipografía Inter autoalojada, azul #2563EB,
  tinta #0F172A, logos oficiales en la barra lateral, el acceso, la cabecera de cada pantalla (colibrí), el pie de
  página, el recibo y el informe PDF.
- Nueva página **Conozca SAVA**: quiénes somos, fundador y CEO (Joseph Javier Sánchez Acuña), planes Basic,
  Stock y Licencia (sin precios, cotización por WhatsApp), servicios Stock, NFC, Setup y Care, negocios que
  confían en SAVA (con autorización) y todos los canales de contacto.
- Soporte por WhatsApp en todo el programa: botón flotante «¿Algo falló? Escríbenos» con el mensaje ya escrito
  (programa, negocio y pantalla), botón en la barra lateral y en el acceso, y reporte de fallas con el detalle
  del error cuando una pantalla falla o la nube no responde.
- Demo pública para posibles clientes (`DEMO_PUBLICA`): clave visible en el acceso, Ajustes y borrado bloqueados,
  y demostración renovada cada día. El negocio de la demo es «Tienda demo · SAVA Basic», Buga.
- Pantalla de acceso nueva con la propuesta de valor de SAVA Basic.

## 0.1.0 · 2026-12-08
- Primera versión de SAVA Basic: programa estándar de inventario y ventas para cualquier comercio, construido
  sobre la base probada de SAVA Stock (almacenamiento atómico en repo privado de GitHub con control por sha y
  guardado en segundo plano, dinero en pesos enteros, cortes en hora de Bogotá).
- Pantallas: Hoy, Vender, Inventario, Ventas, Cuadre de caja, Reportes (con PDF y resumen automático) y Ajustes.
- Genérico: categorías sugeridas más las que escriba el negocio, sin verificación de edad, venta por paquete
  opcional por producto, plantilla de carga masiva vacía con hoja de instrucciones.
- Identidad visual de SAVA Software (azul #1E3660) igual para todos los negocios.
- Demostración con catálogo genérico de miscelánea (44 productos, precios de ejemplo) y 30 días de ventas
  simuladas, con algunos productos bajo el mínimo para mostrar las alertas.
