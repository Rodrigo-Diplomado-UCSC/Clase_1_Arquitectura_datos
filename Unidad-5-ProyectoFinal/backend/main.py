"""API del Proyecto Final · Mercado Sur.

Sirve KPIs, series semanales, resúmenes por tienda/categoría y top de
productos desde la base SQLite construida en la Unidad 1.

Arranque (desde la carpeta backend):
    python -m venv .venv
    .venv\\Scripts\\python -m pip install -r requirements.txt
    .venv\\Scripts\\python -m uvicorn main:app --reload --port 8000

La base se puede reemplazar con la variable de entorno MERCADO_SUR_DB.
"""

import logging
import os
import sqlite3
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path
from typing import Literal, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

CARPETA = Path(__file__).resolve().parent
BASE = Path(os.environ.get("MERCADO_SUR_DB") or CARPETA / "datos" / "mercado_sur.sqlite").resolve()
FECHA = r"^\d{4}-\d{2}-\d{2}$"
Tienda = Optional[Literal["norte", "sur"]]

logger = logging.getLogger("uvicorn.error")
app = FastAPI(title="Mercado Sur · API del Proyecto Final", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------- consultoras

FILTRO_TENDA = "AND (:tienda IS NULL OR v.id_tienda = :tienda)"


def _consultar(sql: str, parametros: dict) -> list[dict]:
    """Ejecuta una consulta de solo lectura contra la base SQLite."""
    try:
        with closing(sqlite3.connect(BASE.as_uri() + "?mode=ro", uri=True)) as conexion:
            conexion.row_factory = sqlite3.Row
            return [dict(fila) for fila in conexion.execute(sql, parametros).fetchall()]
    except sqlite3.Error as error:
        logger.exception("Error consultando la base %s", BASE)
        raise HTTPException(status_code=503, detail="La base de ventas no está disponible.") from error


def _periodo(desde: str, hasta: str, tienda: Tienda) -> dict:
    inicio = date.fromisoformat(desde)
    fin = date.fromisoformat(hasta)
    if fin <= inicio:
        raise HTTPException(status_code=422, detail="La fecha final debe ser posterior a la inicial.")
    return {"desde": inicio.isoformat(), "hasta": fin.isoformat(), "tienda": tienda}


# ------------------------------------------------------------------- endpoints


@app.get("/api/salud", summary="Estado del servicio")
def salud() -> dict:
    filas = _consultar("SELECT COUNT(*) AS n FROM fact_ventas", {})
    rango = _consultar("SELECT MIN(fecha) AS minima, MAX(fecha) AS maximo FROM fact_ventas", {})
    return {
        "estado": "ok",
        "base": str(BASE),
        "lineas_ventas": filas[0]["n"],
        "rango": rango[0],
    }


@app.get("/api/kpis", summary="KPIs del período y cambio vs. período anterior equivalente")
def kpis(
    desde: str = Query(pattern=FECHA),
    hasta: str = Query(pattern=FECHA),
    tienda: Tienda = None,
) -> dict:
    p = _periodo(desde, hasta, tienda)
    inicio, fin = date.fromisoformat(p["desde"]), date.fromisoformat(p["hasta"])
    dias = (fin - inicio).days
    anterior = {**p, "desde": (inicio - timedelta(days=dias)).isoformat(),
                "hasta": inicio.isoformat()}

    sql_totales = """
        SELECT COALESCE(SUM(v.cantidad * v.precio_unitario_clp), 0)      AS monto,
               COALESCE(SUM(v.cantidad), 0)                              AS unidades,
               COUNT(DISTINCT v.id_tienda || '/' || v.folio)             AS boletas
        FROM fact_ventas AS v
        WHERE v.fecha >= :desde AND v.fecha < :hasta """ + FILTRO_TENDA

    actual = _consultar(sql_totales, p)[0]
    previa = _consultar(sql_totales, anterior)[0]
    ticket_actual = round(actual["monto"] / actual["boletas"]) if actual["boletas"] else 0
    ticket_previo = round(previa["monto"] / previa["boletas"]) if previa["boletas"] else 0

    return {
        "periodo": {"desde": p["desde"], "hasta": p["hasta"]},
        "monto_total_clp": actual["monto"],
        "unidades": actual["unidades"],
        "boletas": actual["boletas"],
        "ticket_promedio_clp": ticket_actual,
        "cambio_monto_pct": _cambio(previa["monto"], actual["monto"]),
        "cambio_ticket_pct": _cambio(ticket_previo, ticket_actual),
        "periodo_anterior": {"desde": anterior["desde"], "hasta": anterior["hasta"]},
    }


def _cambio(previo: float, actual: float) -> Optional[float]:
    if not previo:
        return None
    return round((actual - previo) / previo * 100, 1)


@app.get("/api/serie", summary="Serie semanal de ventas (una fila por semana y tienda)")
def serie(
    desde: str = Query(pattern=FECHA),
    hasta: str = Query(pattern=FECHA),
    tienda: Tienda = None,
) -> dict:
    p = _periodo(desde, hasta, tienda)
    filas = _consultar(
        """
        SELECT strftime('%Y-%W', v.fecha)        AS semana,
               MIN(v.fecha)                      AS inicio_semana,
               v.id_tienda                       AS tienda,
               t.nombre                          AS tienda_nombre,
               SUM(v.cantidad)                   AS unidades,
               SUM(v.cantidad * v.precio_unitario_clp) AS monto
        FROM fact_ventas AS v
        JOIN dim_tienda AS t ON v.id_tienda = t.id_tienda
        WHERE v.fecha >= :desde AND v.fecha < :hasta """ + FILTRO_TENDA + """
        GROUP BY semana, v.id_tienda
        ORDER BY semana, v.id_tienda
        """,
        p,
    )
    return {"periodo": p, "series": filas}


@app.get("/api/resumen", summary="Ventas por tienda y categoría en el período")
def resumen(
    desde: str = Query(pattern=FECHA),
    hasta: str = Query(pattern=FECHA),
    tienda: Tienda = None,
) -> dict:
    p = _periodo(desde, hasta, tienda)
    filas = _consultar(
        """
        SELECT t.nombre AS tienda, p.categoria,
               SUM(v.cantidad) AS unidades_vendidas,
               SUM(v.cantidad * v.precio_unitario_clp) AS monto_ventas_clp
        FROM fact_ventas AS v
        JOIN dim_producto AS p ON v.id_producto = p.id_producto
        JOIN dim_tienda AS t ON v.id_tienda = t.id_tienda
        WHERE v.fecha >= :desde AND v.fecha < :hasta """ + FILTRO_TENDA + """
        GROUP BY t.nombre, p.categoria
        ORDER BY t.nombre, p.categoria
        """,
        p,
    )
    return {"periodo": p, "resultados": filas}


@app.get("/api/diario", summary="Ventas diarias por tienda (serie fina para el tablero)")
def diario(
    desde: str = Query(pattern=FECHA),
    hasta: str = Query(pattern=FECHA),
    tienda: Tienda = None,
) -> dict:
    p = _periodo(desde, hasta, tienda)
    filas = _consultar(
        """
        SELECT v.fecha, v.id_tienda AS tienda, t.nombre AS tienda_nombre,
               SUM(v.cantidad) AS unidades,
               SUM(v.cantidad * v.precio_unitario_clp) AS monto
        FROM fact_ventas AS v
        JOIN dim_tienda AS t ON v.id_tienda = t.id_tienda
        WHERE v.fecha >= :desde AND v.fecha < :hasta """ + FILTRO_TENDA + """
        GROUP BY v.fecha, v.id_tienda
        ORDER BY v.fecha, v.id_tienda
        """,
        p,
    )
    return {"periodo": p, "dias": filas}


@app.get("/api/top_productos", summary="Productos más vendidos por monto en el período")
def top_productos(
    desde: str = Query(pattern=FECHA),
    hasta: str = Query(pattern=FECHA),
    tienda: Tienda = None,
    limite: int = Query(default=8, ge=1, le=20),
) -> dict:
    p = {**_periodo(desde, hasta, tienda), "limite": limite}
    filas = _consultar(
        """
        SELECT p.nombre AS producto, p.categoria, t.nombre AS tienda,
               SUM(v.cantidad) AS unidades,
               SUM(v.cantidad * v.precio_unitario_clp) AS monto
        FROM fact_ventas AS v
        JOIN dim_producto AS p ON v.id_producto = p.id_producto
        JOIN dim_tienda AS t ON v.id_tienda = t.id_tienda
        WHERE v.fecha >= :desde AND v.fecha < :hasta """ + FILTRO_TENDA + """
        GROUP BY p.id_producto, p.nombre, p.categoria, t.nombre
        ORDER BY monto DESC
        LIMIT :limite
        """,
        p,
    )
    return {"periodo": p, "productos": filas}