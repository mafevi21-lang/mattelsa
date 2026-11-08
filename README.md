# mattelsa-scraper

Web scraping del catálogo de ropa para mujer de Mattelsa (https://www.mattelsa.net/mujer)
con **requests + BeautifulSoup**, control de versiones con **Git/GitHub** y un pipeline
**CI/CD con GitHub Actions** que ejecuta pruebas, extrae los datos y publica un reporte en **GitHub Pages**.

Proyecto académico, de uso personal.

## Estructura

```
src/mattelsa/
  extractor.py    lectura del bloque JSON-LD (ItemList) de cada página
  scraper.py      descarga, robots.txt, paginación y pausas
  analisis.py     limpieza con pandas, resumen y página HTML
  __main__.py     punto de entrada (python -m mattelsa)
tests/            pruebas con pytest (sin red: usan un fixture y objetos simulados)
.github/workflows/ci-cd.yml   pipeline de integración y despliegue continuo
```

## Instalación y ejecución local

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
pytest -q                                              # pruebas
python -m mattelsa --paginas 5 --pausa 3 --salida site # scraping + reporte
```

La salida queda en `site/`: `index.html` (reporte) y `ropa_mujer_mattelsa.csv` (datos).

## Flujo de trabajo Git

- `main` es la rama estable. Solo recibe cambios por **pull request**.
- Cada tarea se desarrolla en una rama `feature/<tema>` (por ejemplo `feature/extractor-jsonld`).
- Los commits siguen el estilo *Conventional Commits*: `feat:`, `fix:`, `test:`, `ci:`, `docs:`, `chore:`.
- Antes de hacer merge, el pipeline de pruebas debe pasar.

Ejemplo de ciclo:

```bash
git checkout -b feature/mi-cambio
# ... cambios ...
git add -A && git commit -m "feat: descripción corta"
git push -u origin feature/mi-cambio      # abrir el pull request en GitHub
```

## Pipeline CI/CD (GitHub Actions)

| Evento | Job | Qué hace |
|---|---|---|
| push a `feature/**`, pull request a `main` | `test` | instala dependencias, verifica sintaxis y ejecuta `pytest` |
| push a `main`, cada lunes (cron) o manual | `test` → `despliegue` | corre las pruebas, ejecuta el scraping, guarda el CSV como artefacto y publica `site/` en GitHub Pages |

El job de despliegue solo corre si `test` pasa, y solo sobre `main`.

## Activar GitHub Pages (una sola vez)

1. En el repositorio: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
2. Si el repositorio es privado, GitHub Pages requiere plan que lo permita; con repositorio público no hay problema.
3. El sitio queda en `https://<usuario>.github.io/<repositorio>/`.

## Consideraciones éticas y técnicas

- El scraper lee `robots.txt` antes de cada petición y espera 3 segundos entre páginas.
- Usa un user-agent identificable (`MattelsaScraperEducativo`).
- Si Mattelsa bloquea las IP de GitHub Actions, el job de scraping fallará y el reporte no se actualizará; en ese caso el pipeline de pruebas sigue funcionando.
- Los datos son de uso académico.
