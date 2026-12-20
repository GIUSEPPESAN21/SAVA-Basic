"""Rendimiento del termo: 440 ml → 5 frascos de 88 ml o 10 de 44 ml, con enteros."""
import pytest

from core import rendimiento as r

G = r.Presentacion("Frasco 88 ml", 88, 95000, 4500)
P = r.Presentacion("Frasco 44 ml", 44, 55000, 3200)


def test_440_ml_rinde_5_y_10():
    assert r.cuantos_caben(440, 88) == (5, 0)
    assert r.cuantos_caben(440, 44) == (10, 0)
    assert r.cuantos_caben(440, 100) == (4, 40)


def test_merma_baja_el_rendimiento():
    assert r.ml_utiles(440, 10) == 396
    assert r.cuantos_caben(440, 88, 10) == (4, 44)


def test_costo_y_utilidad_por_frasco_enteros():
    sola = r.rendimiento_por_presentacion(440, 220000, [G, P])
    grande, chico = sola[0].lineas[0], sola[1].lineas[0]
    assert (grande.frascos, grande.costo_frasco) == (5, 220000 // 5 + 4500)
    assert (chico.frascos, chico.costo_frasco) == (10, 220000 // 10 + 3200)
    assert grande.utilidad_frasco == 95000 - grande.costo_frasco
    assert isinstance(grande.costo_frasco, int) and isinstance(sola[0].utilidad, int)


def test_mezcla_exacta_y_sobrante():
    exacta = r.analizar(440, 220000, [(G, 2), (P, 6)])
    assert exacta.alcanza and exacta.ml_sobrante == 0 and exacta.ml_usados == 440
    assert exacta.ingreso == 2 * 95000 + 6 * 55000
    # el costo del termo se reparte por ml: no sobra ni falta un peso (salvo redondeo)
    esencia = sum((ln.costo_frasco - ln.presentacion.costo_envase) * ln.frascos for ln in exacta.lineas)
    assert abs(esencia - 220000) <= 8
    corta = r.analizar(440, 220000, [(G, 1), (P, 2)])
    assert corta.alcanza and corta.ml_sobrante == 440 - 88 - 88


def test_mezcla_que_no_alcanza():
    mal = r.analizar(440, 220000, [(G, 6)])
    assert not mal.alcanza and mal.ml_sobrante == 440 - 528


def test_sin_frascos_no_divide_por_cero():
    vacio = r.analizar(440, 220000, [(G, 0)])
    assert vacio.utilidad == 0 and vacio.lineas[0].costo_frasco == 4500
    chico = r.rendimiento_por_presentacion(50, 1000, [G])
    assert chico[0].lineas[0].frascos == 0


def test_precio_cero_no_inventa_utilidad():
    sin_precio = r.Presentacion("Muestra", 10)
    res = r.analizar(440, 220000, [(sin_precio, 44)])
    assert res.utilidad == 0 and res.ingreso == 0


@pytest.mark.parametrize(
    "llamada",
    [
        lambda: r.Presentacion("", 88),
        lambda: r.Presentacion("x" * 61, 88),
        lambda: r.Presentacion("a", 0),
        lambda: r.Presentacion("a", 88, -1),
        lambda: r.cuantos_caben(0, 88),
        lambda: r.cuantos_caben(440, 0),
        lambda: r.ml_utiles(440, 31),
        lambda: r.analizar(440, -1, [(G, 1)]),
        lambda: r.analizar(440, 1, [(G, -1)]),
    ],
)
def test_datos_invalidos(llamada):
    with pytest.raises(r.RendimientoError):
        llamada()
