"""Descarga del listado con requests, control de robots.txt, paginación y pausas."""
import time
import urllib.robotparser as rp

import requests

from .extractor import extraer_productos

BASE = "https://www.mattelsa.net/mujer"
ROBOTS_URL = "https://www.mattelsa.net/robots.txt"
USER_AGENT = "MattelsaScraperEducativo/1.0 (trabajo academico)"


def cargar_robots(url: str = ROBOTS_URL) -> rp.RobotFileParser:
    """Lee el robots.txt del sitio."""
    robots = rp.RobotFileParser(url)
    robots.read()
    return robots


def url_pagina(numero: int) -> str:
    """Página 1 es BASE; las siguientes usan ?page=N."""
    return BASE if numero == 1 else f"{BASE}?page={numero}"


def descargar(url: str, timeout: int = 20) -> str:
    """Pide una página con user-agent identificable y valida el código 200."""
    respuesta = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=timeout)
    respuesta.raise_for_status()
    return respuesta.text


def scrape_listado(max_paginas: int = 5, pausa: float = 3.0, robots=None, descargar_fn=descargar) -> list[dict]:
    """Recorre hasta max_paginas páginas y devuelve los productos sin duplicados.

    Se detiene si robots.txt no permite una URL, si una página no trae productos nuevos
    o si se llega al máximo de páginas.
    """
    robots = robots or cargar_robots()
    vistos: set[str] = set()
    todos: list[dict] = []

    for numero in range(1, max_paginas + 1):
        url = url_pagina(numero)
        if not robots.can_fetch(USER_AGENT, url):
            break

        productos = extraer_productos(descargar_fn(url))
        nuevos = [p for p in productos if p["url"] not in vistos]
        if not nuevos:
            break

        for producto in nuevos:
            producto["pagina"] = numero
            vistos.add(producto["url"])
        todos.extend(nuevos)

        if numero < max_paginas:
            time.sleep(pausa)

    return todos
