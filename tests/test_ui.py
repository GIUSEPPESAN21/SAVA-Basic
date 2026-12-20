"""Pruebas de humo de la interfaz con streamlit.testing (sin navegador)."""
from __future__ import annotations

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")

_PLANTILLA = """
import streamlit as st
from core import config, demo
from core.storage import MemoryBackend, Store
from views.contexto import Ctx
from views import {modulo}

if "store" not in st.session_state:
    s = Store(MemoryBackend())
    demo.cargar_demo(s)
    st.session_state["store"] = s
s = st.session_state["store"]
{modulo}.render(Ctx(store=s, cfg=config.leer(s), en_la_nube=False))
"""


def _vista(modulo: str) -> AppTest:
    at = AppTest.from_string(_PLANTILLA.format(modulo=modulo), default_timeout=90)
    at.run()
    assert not at.exception, at.exception
    return at


def test_login():
    at = AppTest.from_file(APP, default_timeout=90)
    at.run()
    assert not at.exception
    at.text_input[0].input("mala")
    at.button[0].click()
    at.run()
    assert any("incorrecta" in e.value for e in at.error)
    at.text_input[0].input("demo")
    at.button[0].click()
    at.run()
    assert not at.exception
    assert not any(t.label == "Clave" for t in at.text_input)  # ya no está el formulario de acceso


@pytest.mark.parametrize("modulo", ["inicio", "vender", "inventario", "rendimiento", "ventas", "caja", "reportes", "ajustes", "empresa"])
def test_cada_pantalla_carga(modulo):
    _vista(modulo)


def test_venta_completa_desde_la_interfaz():
    at = _vista("vender")
    # escáner: código de barras exacto agrega 1 unidad al carrito
    at.text_input(key="buscar_producto").input("2000000000015").run()
    assert not at.exception
    assert at.session_state["carrito"] == [{"sku": "SB-0001", "modo": "unidad", "cantidad": 1}]
    cobrar = next(b for b in at.button if b.label.startswith("Cobrar"))
    cobrar.click().run()
    assert not at.exception, at.exception
    assert at.session_state["ultima_venta"]["total"] == 95000
    assert any("Venta V-" in s.value for s in at.success)


def test_salir_vuelve_al_acceso():
    at = AppTest.from_file(APP, default_timeout=90)
    at.run()
    at.text_input[0].input("demo")
    at.button[0].click()
    at.run()
    salir = [b for b in at.button if b.label == "Salir"]
    assert salir
    salir[0].click()
    at.run()
    assert not at.exception
    assert any(t.label == "Clave" for t in at.text_input)


def test_termo_440_rinde_5_y_10_y_registra_en_inventario():
    at = _vista("rendimiento")
    assert at.number_input(key="termo_ml").value == 440
    assert any("5 frascos" in s.value and "10 frascos" in s.value for s in at.success)
    # mezcla por defecto 2 x 88 ml + 6 x 44 ml = 440 ml exactos
    assert any("aprovechado al 100" in c.value for c in at.caption)
    sku_antes = at.session_state["store"]
    from core import schema
    from core.inventario import stock_por_sku

    antes = stock_por_sku(sku_antes.tabla(schema.MOVIMIENTOS))
    at.selectbox(key="reg_prod_0").select_index(0).run()
    at.button(key="reg_btn_0").click().run()
    assert not at.exception, at.exception
    despues = stock_por_sku(at.session_state["store"].tabla(schema.MOVIMIENTOS))
    assert sum(despues.values()) - sum(antes.values()) == 2  # entraron 2 frascos de 88 ml


def test_termo_mezcla_que_no_alcanza_avisa():
    at = _vista("rendimiento")
    at.number_input(key="mezcla_0").set_value(6).run()
    assert any("No alcanza" in e.value for e in at.error)
    assert not [b for b in at.button if b.label.startswith("Registrar")]
