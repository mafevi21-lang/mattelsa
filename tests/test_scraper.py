from pathlib import Path

from mattelsa.scraper import BASE, scrape_listado, url_pagina

FIXTURE = (Path(__file__).parent / "fixtures" / "listado.html").read_text(encoding="utf-8")


class RobotsFalso:
    """Imita RobotFileParser: permite solo las URLs de la lista indicada."""

    def __init__(self, permitidas):
        self.permitidas = set(permitidas)

    def can_fetch(self, user_agent, url):
        return url in self.permitidas


def test_url_pagina_usa_page_a_partir_de_la_2():
    assert url_pagina(1) == BASE
    assert url_pagina(2) == f"{BASE}?page=2"


def test_scrape_respeta_robots_y_no_pide_paginas_bloqueadas():
    pedidas = []

    def descargar_falso(url):
        pedidas.append(url)
        return FIXTURE if url == BASE else "<html></html>"

    robots = RobotsFalso([BASE])  # la página 2 no está permitida
    productos = scrape_listado(max_paginas=3, pausa=0, robots=robots, descargar_fn=descargar_falso)

    assert len(productos) == 2
    assert pedidas == [BASE]


def test_scrape_no_duplica_productos_entre_paginas():
    robots = RobotsFalso([BASE, f"{BASE}?page=2"])
    productos = scrape_listado(max_paginas=2, pausa=0, robots=robots,
                               descargar_fn=lambda url: FIXTURE)
    # La segunda página trae los mismos productos: no deben contarse otra vez
    assert len(productos) == 2
    assert productos[0]["pagina"] == 1
