from __future__ import annotations

from datetime import UTC, date, datetime
from pathlib import Path
from urllib.parse import unquote

from core import config, demo, sava, schema
from core.storage import MemoryBackend, Store

ASSETS = Path(__file__).resolve().parent.parent / "assets"


def test_datos_oficiales_de_sava():
    assert sava.EMPRESA == "SAVA Software" and sava.PRODUCTO == "SAVA Basic"
    assert sava.CEO_NOMBRE == "Joseph Javier Sánchez Acuña" and "CEO" in sava.CEO_CARGO
    assert sava.WHATSAPP == "573222074527" and sava.TELEFONO == "+57 322 207 4527"
    assert sava.WEB.startswith("https://") and all(url.startswith("https://") for _, url in sava.REDES)
    assert [p.nombre for p in sava.PLANES][0] == "SAVA Basic"
    assert len(sava.SERVICIOS) == 4 and all(len(s.incluye) == 4 for s in sava.SERVICIOS)


def test_sin_precios_publicados():
    """Regla de SAVA: el programa no publica precios; la cotización va por WhatsApp."""
    textos = [sava.DESCRIPCION, sava.CEO_PERFIL, sava.NOTA_DIAN]
    for plan in sava.PLANES:
        textos += [plan.para_quien, *plan.incluye]
    for s in sava.SERVICIOS:
        textos += [s.linea, *s.incluye, s.mensaje]
    assert not any("$" in t for t in textos)


def test_logos_y_clientes_existen():
    for nombre in ("logo_blanco.png", "logo_oscuro.png", "colibri_blanco.png", "icono.png"):
        assert (ASSETS / nombre).exists()
    for c in sava.CLIENTES:
        assert (ASSETS / c.logo).exists() and c.instagram.startswith("https://www.instagram.com/")


def test_enlaces_whatsapp():
    assert sava.enlace_whatsapp() == "https://wa.me/573222074527"
    url = sava.enlace_soporte("Tienda Doña Rosa", "Vender", "no carga el lector")
    assert url.startswith("https://wa.me/573222074527?text=")
    texto = unquote(url.split("text=")[1])
    assert "SAVA Basic" in texto and "Tienda Doña Rosa" in texto and "Vender" in texto and "lector" in texto
    assert unquote(sava.enlace_soporte()).endswith("Qué pasó:")
    assert len(sava.mensaje_soporte(detalle="x" * 1000)) < 400
    assert "SAVA Stock" in unquote(sava.enlace_cotizacion("SAVA Stock"))
    assert "visita gratis" in unquote(sava.enlace_diagnostico())


def test_demo_lleva_datos_de_sava_y_se_renueva():
    ahora = datetime(2026, 12, 8, 17, 0, tzinfo=UTC)
    s = Store(MemoryBackend())
    demo.cargar_demo(s, ahora=ahora)
    cfg = config.leer(s)
    assert cfg["negocio.nombre"] == "Tienda demo · SAVA Basic" and cfg["negocio.whatsapp"] == sava.WHATSAPP
    assert cfg["demo.fecha"] == "2026-12-08"
    assert not demo.necesita_renovar(cfg, date(2026, 12, 8))
    assert demo.necesita_renovar(cfg, date(2026, 12, 9))
    assert not demo.necesita_renovar({"demo.fecha": "2026-01-01"}, date(2026, 12, 9))
    # un negocio que ya puso su nombre no lo pierde al cargar la demo
    config.guardar(s, {"negocio.nombre": "Papelería El Lápiz"})
    demo.cargar_demo(s, ahora=ahora)
    assert config.leer(s)["negocio.nombre"] == "Papelería El Lápiz"
    assert (s.tabla(schema.CONFIG)["clave"] == "demo.fecha").sum() == 1
    demo.empezar_en_limpio(s)
    assert "demo.fecha" not in set(s.tabla(schema.CONFIG)["clave"])


def test_ventajas_de_stock_sobre_basic():
    extra = sava.ventajas(0, 1)
    assert "Centro de inventario: días que alcanza cada producto y fecha en que se agota" in extra
    assert "Resumen del negocio con IA" in extra
    assert "Vender, inventario, cuadre de caja e historial" not in extra  # Basic ya lo tiene
    assert "Usuarios por rol con clave propia y trazabilidad" not in extra  # es de Licencia
    assert "Usuarios por rol con clave propia y trazabilidad" in sava.ventajas(1, 2)
    assert not any("$" in x for x in extra)
