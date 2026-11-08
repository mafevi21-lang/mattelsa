from pathlib import Path

from mattelsa.extractor import extraer_productos

FIXTURE = Path(__file__).parent / "fixtures" / "listado.html"


def _html():
    return FIXTURE.read_text(encoding="utf-8")


def test_extrae_los_dos_productos_del_listado():
    productos = extraer_productos(_html())
    assert len(productos) == 2


def test_campos_del_primer_producto():
    primero = extraer_productos(_html())[0]
    assert primero["nombre"] == "Camiseta Crop Marfil Ilustración"
    assert primero["marca"] == "Mattelsa"
    assert primero["sku"] == "38140"
    assert primero["precio_min"] == 105000
    assert primero["precio_max"] == 105000
    assert primero["n_variantes"] == 4
    assert primero["url"].endswith("/p")


def test_disponibilidad_se_marca_si_hay_una_variante_en_stock():
    productos = extraer_productos(_html())
    assert productos[0]["disponible"] is True
    assert productos[1]["disponible"] is False


def test_html_sin_itemlist_devuelve_lista_vacia():
    html = '<html><script type="application/ld+json">{"@type":"WebSite"}</script></html>'
    assert extraer_productos(html) == []


def test_json_invalido_se_ignora():
    html = '<script type="application/ld+json">{no es json</script>'
    assert extraer_productos(html) == []
