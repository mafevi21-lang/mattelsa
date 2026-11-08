"""Extrae los productos de una página del listado leyendo el bloque JSON-LD (schema.org)."""
import json

from bs4 import BeautifulSoup


def extraer_productos(html: str) -> list[dict]:
    """Devuelve una lista de productos (dicts) a partir del HTML de una página del listado.

    Busca los bloques <script type="application/ld+json"> de tipo ItemList y arma un
    diccionario por producto. Si la página no trae un ItemList, devuelve [].
    """
    soup = BeautifulSoup(html, "html.parser")
    productos: list[dict] = []

    for script in soup.find_all("script", type="application/ld+json"):
        try:
            datos = json.loads(script.get_text())
        except json.JSONDecodeError:
            continue

        if not (isinstance(datos, dict) and datos.get("@type") == "ItemList"):
            continue

        for elemento in datos.get("itemListElement", []):
            productos.append(_producto_desde_item(elemento.get("item", {})))

    return productos


def _producto_desde_item(prod: dict) -> dict:
    oferta = prod.get("offers") or {}
    variantes = oferta.get("offers") or []
    return {
        "nombre": prod.get("name"),
        "marca": (prod.get("brand") or {}).get("name"),
        "sku": prod.get("sku"),
        "url": prod.get("@id"),
        "descripcion": prod.get("description"),
        "precio_min": oferta.get("lowPrice"),
        "precio_max": oferta.get("highPrice"),
        "n_variantes": oferta.get("offerCount"),
        # Disponible si al menos una variante está en stock
        "disponible": any("InStock" in v.get("availability", "") for v in variantes),
        "imagen": prod.get("image"),
    }
