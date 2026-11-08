"""Limpieza con pandas, resumen estadístico y generación de la página de reporte."""
import html
from pathlib import Path

import pandas as pd


def a_dataframe(productos: list[dict]) -> pd.DataFrame:
    """Convierte la lista de productos en DataFrame limpio (sin duplicados por URL)."""
    df = pd.DataFrame(productos)
    if df.empty:
        return df

    df = df.drop_duplicates(subset="url").copy()
    df["precio_min"] = pd.to_numeric(df["precio_min"], errors="coerce")
    df["precio_max"] = pd.to_numeric(df["precio_max"], errors="coerce")
    df["precio_promedio"] = (df["precio_min"] + df["precio_max"]) / 2
    # El tipo de prenda es la primera palabra del nombre: Camiseta, Falda, Body...
    df["tipo"] = df["nombre"].fillna("").str.split().str[0].fillna("")
    df["disponible"] = df["disponible"].astype(bool)
    return df


def resumen(df: pd.DataFrame) -> dict:
    """Indicadores generales y precio por tipo de prenda."""
    por_tipo = (df.groupby("tipo")["precio_promedio"]
                  .agg(cantidad="count", promedio="mean", mediana="median")
                  .sort_values("cantidad", ascending=False)
                  .round(0)
                  .reset_index())
    return {
        "total": int(len(df)),
        "precio_min": float(df["precio_min"].min()),
        "precio_max": float(df["precio_max"].max()),
        "precio_promedio": float(round(df["precio_promedio"].mean(), 0)),
        "precio_mediano": float(df["precio_promedio"].median()),
        "disponibles": int(df["disponible"].sum()),
        "por_tipo": por_tipo,
    }


def _cop(valor: float) -> str:
    return f"$ {valor:,.0f}".replace(",", ".")


def generar_sitio(df: pd.DataFrame, carpeta: str | Path) -> Path:
    """Escribe carpeta/index.html con el resumen y la tabla de productos."""
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    r = resumen(df)

    filas_tipo = "".join(
        f"<tr><td>{html.escape(str(t.tipo))}</td><td>{t.cantidad}</td><td>{_cop(t.promedio)}</td></tr>"
        for t in r["por_tipo"].itertuples()
    )
    filas_productos = "".join(
        f"<tr><td><a href=\"{html.escape(str(p.url))}\">{html.escape(str(p.nombre))}</a></td>"
        f"<td>{_cop(p.precio_min)}</td><td>{'Sí' if p.disponible else 'No'}</td></tr>"
        for p in df.itertuples()
    )
    pagina = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Catálogo de ropa para mujer – Mattelsa</title>
<style>
 body {{ font-family: Arial, sans-serif; margin: 2rem auto; max-width: 960px; padding: 0 1rem; color: #222; }}
 h1 {{ color: #1F3864; }} table {{ border-collapse: collapse; width: 100%; margin: 1rem 0; }}
 th, td {{ border: 1px solid #ccc; padding: .4rem .6rem; text-align: left; }}
 th {{ background: #D9E2F3; }} .kpi {{ display: flex; gap: 1rem; flex-wrap: wrap; }}
 .kpi div {{ background: #f2f5fb; padding: .8rem 1rem; border-radius: 6px; min-width: 150px; }}
</style>
</head>
<body>
<h1>Catálogo de ropa para mujer – Mattelsa</h1>
<p>Datos extraídos del listado público con BeautifulSoup. Actualización automática desde GitHub Actions.</p>
<div class="kpi">
 <div><strong>Productos</strong><br>{r['total']}</div>
 <div><strong>Precio mínimo</strong><br>{_cop(r['precio_min'])}</div>
 <div><strong>Precio máximo</strong><br>{_cop(r['precio_max'])}</div>
 <div><strong>Precio promedio</strong><br>{_cop(r['precio_promedio'])}</div>
 <div><strong>Precio mediano</strong><br>{_cop(r['precio_mediano'])}</div>
 <div><strong>Disponibles</strong><br>{r['disponibles']} de {r['total']}</div>
</div>
<h2>Precio por tipo de prenda</h2>
<table><thead><tr><th>Tipo</th><th>Productos</th><th>Precio promedio</th></tr></thead>
<tbody>{filas_tipo}</tbody></table>
<h2>Productos</h2>
<table><thead><tr><th>Producto</th><th>Precio desde</th><th>Disponible</th></tr></thead>
<tbody>{filas_productos}</tbody></table>
</body>
</html>
"""
    salida = carpeta / "index.html"
    salida.write_text(pagina, encoding="utf-8")
    return salida
