"""Punto de entrada: python -m mattelsa --paginas 5 --pausa 3 --salida site"""
import argparse
import sys
from pathlib import Path

from .analisis import a_dataframe, generar_sitio, resumen
from .scraper import scrape_listado


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Scraping del catálogo de Mattelsa (mujer).")
    parser.add_argument("--paginas", type=int, default=5, help="número máximo de páginas")
    parser.add_argument("--pausa", type=float, default=3.0, help="segundos entre páginas")
    parser.add_argument("--salida", default="site", help="carpeta de salida")
    args = parser.parse_args(argv)

    productos = scrape_listado(max_paginas=args.paginas, pausa=args.pausa)
    if not productos:
        print("No se obtuvieron productos. Revisa robots.txt, la conexión o los selectores.")
        return 1

    df = a_dataframe(productos)
    carpeta = Path(args.salida)
    carpeta.mkdir(parents=True, exist_ok=True)
    df.to_csv(carpeta / "ropa_mujer_mattelsa.csv", index=False, encoding="utf-8-sig")
    generar_sitio(df, carpeta)

    r = resumen(df)
    print(f"Productos: {r['total']} | mediana: {r['precio_mediano']:.0f} COP | "
          f"disponibles: {r['disponibles']} | salida: {carpeta.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
