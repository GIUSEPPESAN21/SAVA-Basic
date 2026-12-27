# Manual de uso · SAVA Basic

## Primer día
1. Entre con la clave que le entregó SAVA. La sesión queda abierta 12 horas en ese equipo, aunque recargue la página;
   en un equipo compartido toque **Salir** al terminar.
2. **Ajustes → Datos del negocio**: escriba el nombre, ciudad, WhatsApp y el mensaje del recibo.
3. **Inventario → Carga masiva**: descargue la plantilla, escriba un producto por fila (nombre, precio, costo,
   stock mínimo, stock actual y código de barras si tiene) y súbala. También puede crear productos uno a uno en
   **Nuevo producto**.
4. Si cargaron la demostración, vaya a **Ajustes → Opciones de demostración → Empezar con datos reales**.

## Vender
1. Escanee el código de barras (se agrega 1 unidad sola) o escriba parte del nombre: «arroz 500», «cuaderno».
2. Toque **Agregar**. Si el producto también se vende por paquete, verá **+1** (unidad) y **×12** (paquete).
3. Ajuste cantidades en la cuenta, ponga el descuento si aplica y elija el medio de pago.
4. En efectivo, toque o escriba lo que le entregaron: el programa calcula el cambio.
5. Pulse **Cobrar**. Puede enviar el recibo por WhatsApp. El recibo es interno; la factura electrónica se hace
   con su facturador.

## Inventario
- **Existencias**: qué hay, qué está bajo el mínimo y qué está agotado. Se descarga en Excel.
- **Qué pedir**: cantidad sugerida según lo que se vende y el mínimo de cada producto.
- **Entrada de mercancía**: registre lo que llega del proveedor con el costo de la factura.
- **Ajuste por conteo**: cuando el conteo no coincide (producto dañado, vencido, merma), con el motivo.
- **Nuevo / Editar producto**: la categoría se elige de la lista o se escribe una nueva. Elija «Se vende: Por kilo»
  para productos a granel (ver «Vender por kilo»). La plantilla de carga masiva tiene la columna `unidad_venta` (`unidad`
  o `kg`).
- **Crear con código de barras**: ver abajo.

## Escanear con la cámara del celular (sin lector)
- En **Vender**, active «Escanear con la cámara del celular» y toque **Escanear producto**. Apunte la cámara de atrás al
  código: al leerlo, la cámara se apaga sola y el producto entra a la cuenta. Toque **Escanear otro** para el siguiente.
- La primera vez el navegador pide permiso para la cámara: toque **Permitir**. Si lo negó, toque el candado junto a la
  dirección de la página, permita la cámara y vuelva a intentar.
- Lee EAN-13, EAN-8, UPC-A, UPC-E y Code 128. No usa IA ni internet: el código se lee en el mismo celular y al programa
  solo llega el número.
- ¿La cámara en vivo no abre? Abra **«Tome una foto del código»**, tome la foto y el programa lee el número. La foto no
  se guarda. Siempre puede escribir el código a mano o usar un lector USB en el campo de búsqueda.

## Crear un producto con el código de barras
1. **Inventario → Crear con código de barras**: escanee el producto o escriba el código.
2. Si el código ya está en su catálogo, el programa lo dice y lo abre en **Editar producto**.
3. Si es nuevo, busca el nombre en **Open Food Facts** (base libre de productos) y lo deja escrito, con la presentación y
   una categoría sugerida. **Revíselo**: puede estar en otro idioma o incompleto.
4. Complete precio, costo, stock mínimo y stock inicial y toque **Crear producto**.
5. Si Open Food Facts no lo tiene (pasa con muchos productos de tienda colombianos) o no hay internet, igual puede crear el
   producto escribiendo el nombre. Solo se envía el número del código, nada de su negocio.

## Vender por kilo (balanza)
- Al crear o editar un producto, elija **Se vende: Por kilo**. El **precio y el costo son por kilo**, y el **stock, el
  stock mínimo, las entradas y los ajustes van en gramos** (1 kg = 1000 g; 2,5 kg = 2500 g).
- En **Vender**, la tarjeta dice «Kilo $…» y tiene el botón **Pesar**: escriba los gramos que marca la balanza y toque
  **Agregar a la cuenta**. El total se calcula solo (precio por kilo × gramos ÷ 1000, redondeado al peso).
- **Códigos de balanza (GS1 Colombia)**: si su balanza imprime etiquetas, registre el producto con el número de artículo de
  la balanza (por ejemplo `123`). Al escanear la etiqueta:
  - si empieza por **24 o 29**, trae el **peso** y el producto entra con esos gramos;
  - si empieza por **25, 26 o 27**, trae el **precio** y la línea se cobra a ese precio (el stock se descuenta según el
    precio por kilo).
- En la cuenta, el recibo y los reportes se ve «1,25 kg × $ 18.000 por kilo». Una pesada no se cambia con + y −:
  bórrela y vuelva a pesar. En los totales de unidades, cada pesada cuenta como 1.
- Un producto que ya tiene stock no se cambia de «por unidad» a «por kilo» (ni al revés): primero deje el stock en 0 con
  un ajuste por conteo.

## Cuadre de caja
Al cerrar, escriba la base con la que abrió y el efectivo contado. El programa dice si cuadra, sobra o falta.

## Reportes
Elija el periodo y vea ventas, utilidad, horas fuertes y productos estrella. Descargue el informe en PDF.

## Ventas
Busque una venta, reenvíe el recibo o anúlela con el motivo (las unidades vuelven al inventario).

## Respaldo
**Ajustes → Descargar respaldo completo** baja toda la base en Excel. Guárdelo de vez en cuando.

## Soporte de SAVA
- En todas las pantallas está el botón verde **«¿Algo falló? Escríbenos»**: abre el WhatsApp de SAVA
  (+57 322 207 4527) con el mensaje ya escrito con su negocio y la pantalla donde está.
- Si una pantalla muestra «Algo salió mal», use **Reportar la falla a SAVA por WhatsApp**: el mensaje lleva el
  detalle del error para que lo resolvamos rápido. Sus datos quedan a salvo.
- En **Conozca SAVA** están los planes, servicios y todos nuestros canales de contacto.
