"""La app con varios negocios: enlace ?n=, clave propia, un Excel por negocio y la pantalla Negocios."""
from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from core import schema, tenants
from views import contexto

APP = str(Path(__file__).resolve().parent.parent / "app.py")


@pytest.fixture(autouse=True)
def _limpio():
    st.cache_resource.clear()
    yield
    st.cache_resource.clear()


def _app(slug: str = "", **secretos) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=90)
    if slug:
        at.query_params["n"] = slug
    for k, v in secretos.items():
        at.secrets[k] = v
    at.run()
    assert not at.exception, at.exception
    return at


def _entrar(at: AppTest, clave: str) -> AppTest:
    at.text_input[0].input(clave)
    at.button[0].click()
    at.run()
    assert not at.exception, at.exception
    return at


def test_enlace_desconocido_no_entra_ni_filtra():
    at = _app("no-existe")
    assert any("No encontramos ese negocio" in e.value for e in at.error)
    assert not at.text_input  # sin formulario de clave


def test_perfumes_demo_existe_sin_crearlo_y_muestra_la_clave_compartida():
    at = _app("perfumes-demo", APP_PASSWORD="Sava 2026")
    assert any("Sava 2026" in i.value for i in at.info)  # demo pública: la clave está a la vista
    for _ in range(6):  # en la demo pública no hay bloqueo: la clave está a la vista
        _entrar(at, "mala")
    assert any("incorrecta" in e.value for e in at.error)
    assert not any("bloqueado" in e.value for e in at.error)


def test_perfumes_demo_entra_con_la_clave_y_ve_perfumeria():
    at = _app("perfumes-demo", APP_PASSWORD="Sava 2026")
    at.text_input[0].input("Sava 2026")
    at.button[0].click()
    at.run()
    assert not at.exception, at.exception
    assert at.session_state["autenticado"] == "perfumes-demo"
    assert any("Perfumes Demo" in str(m.value) for m in at.markdown)


def test_la_clave_del_negocio_principal_no_abre_otro_negocio():
    at = _app("perfumes-demo", APP_PASSWORD="Sava 2026")
    at.session_state["autenticado"] = "_"  # sesión abierta en el negocio principal
    at.run()
    assert at.text_input  # sigue pidiendo clave en perfumes-demo


def test_cada_negocio_escribe_en_su_propio_excel_y_nunca_en_el_principal(monkeypatch):
    secretos = {"GITHUB_TOKEN": "t", "GITHUB_REPO": "u/datos", "GITHUB_BRANCH": "main", "GITHUB_DB_PATH": ""}
    monkeypatch.setattr(contexto, "_secreto", lambda n, d="": secretos.get(n) or d)
    monkeypatch.setattr(contexto, "_store", lambda repo, rama, ruta, perfil: (repo, rama, ruta, perfil))
    assert contexto.store_de(None) == ("u/datos", "main", "SAVA_BASIC_DB.xlsx", "general")
    perfumes = contexto.store_de(tenants.DEMOS["perfumes-demo"])
    assert perfumes == ("u/datos", "main", "negocios/perfumes-demo.xlsx", "perfumeria")


def test_en_memoria_cada_negocio_tiene_su_propia_base():
    principal = contexto.store_de(None)
    perfumes = contexto.store_de(contexto.directorio().obtener("perfumes-demo"))
    assert principal is not perfumes and not perfumes.tabla(schema.PRODUCTOS).empty


def test_negocios_pide_la_clave_maestra():
    at = AppTest.from_string(
        "from views import negocios\nfrom views.contexto import Ctx, obtener_ctx\nnegocios.render(obtener_ctx())",
        default_timeout=90,
    )
    at.run()
    assert any("MASTER_PASSWORD" in w.value for w in at.warning)  # sin secreto no se puede crear nada
    at.secrets["MASTER_PASSWORD"] = "maestra-2026"
    at.run()
    at.text_input[0].input("mala").run()
    at.button[0].click().run()
    assert any("incorrecta" in e.value for e in at.error)
    at.text_input[0].input("maestra-2026")
    at.button[0].click().run()
    assert at.session_state["master_ok"] is True


def test_crear_negocio_y_entrar_con_su_clave():
    at = AppTest.from_string(
        "from views import negocios\nfrom views.contexto import obtener_ctx\nnegocios.render(obtener_ctx())",
        default_timeout=90,
    )
    at.secrets["MASTER_PASSWORD"] = "maestra-2026"
    at.session_state["master_ok"] = True
    at.run()
    assert not at.exception, at.exception
    at.text_input[0].input("Perfumería Ana")
    [c for c in at.checkbox if "ejemplo" in c.label][0].check()
    [b for b in at.button if b.label == "Crear negocio"][0].click().run()
    assert not at.exception, at.exception
    nueva = at.session_state["negocio_nueva_clave"]
    assert nueva["slug"] == "perfumeria-ana"
    # el negocio nuevo ya abre con su enlace y su clave generada
    app = _app("perfumeria-ana")
    _entrar(app, nueva["clave"])
    assert app.session_state["autenticado"] == "perfumeria-ana"
    # la clave compartida de la app NO abre un negocio con clave propia
    otra = _app("perfumeria-ana", APP_PASSWORD="Sava 2026")
    _entrar(otra, "Sava 2026")
    assert any("incorrecta" in e.value for e in otra.error)
