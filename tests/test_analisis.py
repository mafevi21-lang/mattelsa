import tempfile
from pathlib import Path

from mattelsa.analisis import a_dataframe, generar_sitio, resumen
from mattelsa.extractor import extraer_productos

FIXTURE = (Path(__file__).parent / "fixtures" / "listado.html").read_text(encoding="utf-8")


def _df():
    productos = extraer_productos(FIXTURE)
    # Se repite el listado para comprobar que no se duplica
    return a_dataframe(productos + productos)


def test_elimina_duplicados_por_url():
    assert len(_df()) == 2


def test_tipo_es_la_primera_palabra_del_nombre():
    assert list(_df()["tipo"]) == ["Camiseta", "Falda"]


def test_resumen_de_precios_y_disponibilidad():
    r = resumen(_df())
    assert r["total"] == 2
    assert r["precio_min"] == 105000
    assert r["precio_max"] == 139000
    assert r["precio_mediano"] == 122000  # mediana de 105.000 y 139.000
    assert r["disponibles"] == 1


def test_generar_sitio_escribe_index_html():
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = generar_sitio(_df(), carpeta)
        contenido = Path(ruta).read_text(encoding="utf-8")
        assert ruta.name == "index.html"
        assert "Catálogo de ropa para mujer" in contenido
        assert "Camiseta Crop Marfil" in contenido
