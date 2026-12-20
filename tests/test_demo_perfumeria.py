"""Perfil «Perfumes Demo»: catálogo, números coherentes y pantalla del termo detrás del secreto."""
from datetime import UTC, datetime
from pathlib import Path

from streamlit.testing.v1 import AppTest

from core import catalogo, config, demo, schema
from core.inventario import stock_por_sku
from core.storage import MemoryBackend, Store

AHORA = datetime(2026, 12, 7, 20, 0, tzinfo=UTC)


def test_perfil_desconocido_cae_en_la_demo_general():
    assert demo.perfil_de(None).nombre == demo.PERFIL_GENERAL
    assert demo.perfil_de("otra cosa").nombre == demo.PERFIL_GENERAL
    assert demo.perfil_de(" Perfumeria ").nombre == demo.PERFIL_PERFUMERIA


def test_catalogo_de_perfumeria_es_valido():
    cat = catalogo.leer_catalogo_demo(demo.PERFILES[demo.PERFIL_PERFUMERIA].catalogo)
    assert len(cat) >= 30 and not cat.duplicated(["nombre", "presentacion"]).any()
    assert {"Frasco 88 ml", "Frasco 44 ml"} <= set(cat["presentacion"])
    # cada categoría del catálogo tiene peso de venta propio
    assert set(cat["categoria"]) <= set(demo.PERFILES[demo.PERFIL_PERFUMERIA].peso_categoria)


def test_demo_perfumeria_consistente():
    s = Store(MemoryBackend())
    demo.cargar_demo(s, ahora=AHORA, perfil="perfumeria")
    assert config.leer(s)["negocio.nombre"] == "Perfumes Demo"
    assert min(stock_por_sku(s.tabla(schema.MOVIMIENTOS)).values()) >= 0
    ventas, items = s.tabla(schema.VENTAS), s.tabla(schema.VENTA_ITEMS)
    assert len(ventas) > 150
    assert (items.groupby("venta_id")["total_linea"].sum() == ventas.set_index("id")["subtotal"]).all()
    assert ventas["total"].mean() > 60000  # ticket alto de perfumería


def test_demo_general_no_cambia():
    s = Store(MemoryBackend())
    demo.cargar_demo(s, ahora=AHORA)
    assert config.leer(s)["negocio.nombre"] == "Tienda demo · SAVA Basic"


_PLANTILLA = """
import streamlit as st
from core import config, demo
from core.storage import MemoryBackend, Store
from views.contexto import Ctx
from views import rendimiento

if "store" not in st.session_state:
    s = Store(MemoryBackend())
    demo.cargar_demo(s, perfil="perfumeria")
    st.session_state["store"] = s
s = st.session_state["store"]
rendimiento.render(Ctx(store=s, cfg=config.leer(s), en_la_nube=False))
"""


def _termo() -> AppTest:
    at = AppTest.from_string(_PLANTILLA, default_timeout=90)
    at.run()
    assert not at.exception, at.exception
    return at


def test_termo_440_rinde_5_y_10_y_registra_en_inventario():
    at = _termo()
    assert at.number_input(key="termo_ml").value == 440
    assert any("5 frascos" in s.value and "10 frascos" in s.value for s in at.success)
    assert any("aprovechado al 100" in c.value for c in at.caption)  # mezcla 2 x 88 + 6 x 44
    antes = stock_por_sku(at.session_state["store"].tabla(schema.MOVIMIENTOS))
    at.selectbox(key="reg_prod_0").select_index(0).run()
    at.button(key="reg_btn_0").click().run()
    assert not at.exception, at.exception
    despues = stock_por_sku(at.session_state["store"].tabla(schema.MOVIMIENTOS))
    assert sum(despues.values()) - sum(antes.values()) == 2  # entraron 2 frascos de 88 ml


def test_termo_mezcla_que_no_alcanza_avisa():
    at = _termo()
    at.number_input(key="mezcla_0").set_value(6).run()
    assert any("No alcanza" in e.value for e in at.error)
    assert not [b for b in at.button if b.label.startswith("Registrar")]


def test_perfil_negocio_sale_del_secreto(monkeypatch):
    from views import contexto

    monkeypatch.setattr(contexto, "_secreto", lambda nombre, defecto="": "")
    assert contexto.perfil_negocio() == "general"
    monkeypatch.setattr(contexto, "_secreto", lambda nombre, defecto="": "perfumeria")
    assert contexto.perfil_negocio() == "perfumeria"


def test_app_arranca_con_el_perfil_de_perfumeria():
    at = AppTest.from_file(str(Path(__file__).resolve().parent.parent / "app.py"), default_timeout=90)
    at.secrets["PERFIL_NEGOCIO"] = "perfumeria"
    at.run()
    at.text_input[0].input("demo")
    at.button[0].click().run()
    assert not at.exception, at.exception
    assert any("Perfumes Demo" in str(m.value) for m in at.markdown)
