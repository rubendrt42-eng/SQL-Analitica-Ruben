"""Conexión a la base de datos del servidor y cálculos del tablero.

La app lee el modelo estrella (vistas v_asignacion y v_habilidad_persona) con SQLAlchemy.
Sin configuración usa bd/ot_estrella.db, que vive en el servidor junto a la app. Si existe la
variable de entorno DB_URL, lee de esa base, por ejemplo PostgreSQL en Supabase:
    export DB_URL="postgresql://USUARIO:CLAVE@HOST:5432/postgres"

Los costos se recalculan aquí con el factor administrativo que se elija (OT usa 1.25), así que
la base guarda el sueldo total integrado y el tablero no depende de un factor fijo.

Este módulo no depende de ninguna librería de interfaz: el caché es functools.lru_cache y la
URL de la base sale del entorno, así que la misma lógica sirve para la app de Dash, para los
scripts de capturas y para pruebas desde la terminal.
"""
import os
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from sqlalchemy import create_engine

AQUI = Path(__file__).resolve().parent
HORAS_MES = 176
TC = 18.55
FACTOR = 1.25
FACTORES = (1.20, 1.25, 1.30)
ESCENARIOS = (40, 45, 50)
META = (0.20, 0.30)
ESTADOS = ["Asignado", "En banca", "Por confirmar", "No facturable"]
NIVELES = ["Básico", "Intermedio", "Avanzado", "Experto"]
VENTANAS = ["0 a 30 días", "31 a 60 días", "61 a 90 días", "Más de 90 días", "Indefinida", "Sin fecha de fin"]
CORTE = "2026-11-16"

SQL = {
    "asignaciones": "SELECT * FROM v_asignacion ORDER BY id_hecho",
    "colaboradores": """
SELECT sk_colaborador, id_colaborador, tipo_colaborador, es_facturable, puesto, nivel, departamento, ciudad,
       antiguedad_anios, sueldo_total_integrado, costo_faltante, n_habilidades, n_avanzado_experto,
       tecnologia_principal, estado_banca
FROM dim_colaborador""",
    "habilidades": "SELECT * FROM v_habilidad_persona",
    "catalogo": "SELECT sk_habilidad, codigo_habilidad, tecnologia, descripcion, nombre_completo, tipo FROM dim_habilidad",
    "conteos": """
SELECT 'fact_asignacion' AS tabla, COUNT(*) AS renglones FROM fact_asignacion
UNION ALL SELECT 'dim_colaborador', COUNT(*) FROM dim_colaborador
UNION ALL SELECT 'dim_proyecto', COUNT(*) FROM dim_proyecto
UNION ALL SELECT 'dim_cliente', COUNT(*) FROM dim_cliente
UNION ALL SELECT 'dim_fecha', COUNT(*) FROM dim_fecha
UNION ALL SELECT 'dim_detalle_asignacion', COUNT(*) FROM dim_detalle_asignacion
UNION ALL SELECT 'dim_calidad', COUNT(*) FROM dim_calidad
UNION ALL SELECT 'dim_habilidad', COUNT(*) FROM dim_habilidad
UNION ALL SELECT 'puente_colaborador_habilidad', COUNT(*) FROM puente_colaborador_habilidad""",
}


def _url():
    return os.environ.get("DB_URL") or f"sqlite:///{AQUI / 'bd' / 'ot_estrella.db'}"


@lru_cache(maxsize=1)
def motor():
    return create_engine(_url(), pool_pre_ping=True)


def origen():
    e = motor()
    if e.dialect.name == "sqlite":
        return "SQLite · bd/ot_estrella.db en el servidor de la app"
    nombre = {"postgresql": "PostgreSQL", "mysql": "MySQL", "mssql": "SQL Server"}.get(e.dialect.name, e.dialect.name)
    return f"{nombre} · {e.url.host}"


@lru_cache(maxsize=None)
def _leer_cacheado(nombre):
    # Como cadena y no como text(): ninguna consulta lleva parámetros, así que text() no aporta
    # nada y una cadena sirve igual si pandas usa su ruta DBAPI2. Lo que de verdad hace falta es
    # SQLAlchemy 2.1 o más (ver requirements.txt): con la 2.0, pandas 3.x no reconoce esta
    # conexión como de SQLAlchemy, se va a esa otra ruta y la lectura truena.
    with motor().connect() as con:
        return pd.read_sql(SQL[nombre], con)


def leer(nombre):
    """Lee una consulta de la base. El resultado se guarda en memoria y se entrega una copia,
    para que quien la use pueda agregarle columnas sin ensuciar el caché."""
    return _leer_cacheado(nombre).copy()


# ---------- cálculos con los supuestos que elige el usuario ----------

def margen(ingreso, costo):
    return (ingreso - costo) / costo


def colaboradores(factor):
    """La lectura de la base ya viene cacheada; el cálculo sobre 75 renglones es instantáneo, así que
    aquí no se cachea para que nadie reciba el mismo DataFrame y le ensucie columnas a los demás."""
    c = leer("colaboradores")
    c["costo_mensual"] = c.sueldo_total_integrado * factor
    c["costo_hora"] = c.costo_mensual / HORAS_MES
    return c


def asignaciones(factor, tc):
    a = leer("asignaciones")
    a["costo_hora"] = a.sueldo_total_integrado * factor / HORAS_MES
    a["costo_mes"] = a.costo_hora * a.horas_mes
    for t in ESCENARIOS:
        a[f"ingreso_{t}"] = t * tc * a.horas_mes
    a["con_proyecto"] = a.sk_proyecto != 0
    return a


def con_proyecto(a):
    return a[a.con_proyecto & a.costo_mes.notna()].copy()


def resumen(factor, tc, tarifa):
    c, a = colaboradores(factor), asignaciones(factor, tc)
    ap = con_proyecto(a)
    nomina = c.costo_mensual.sum()
    asignado = ap.costo_mes.sum()
    por_estado = c.groupby("estado_banca").agg(personas=("id_colaborador", "count"),
                                               costo=("costo_mensual", "sum")).reindex(ESTADOS)
    ingreso = ap[f"ingreso_{tarifa}"].sum()
    return {
        "nomina": nomina,
        "asignado": asignado,
        "pct_asignado": asignado / nomina,
        "banca": por_estado.loc["En banca", "costo"],
        "banca_personas": int(por_estado.loc["En banca", "personas"]),
        "por_confirmar": por_estado.loc["Por confirmar", "costo"],
        "por_confirmar_personas": int(por_estado.loc["Por confirmar", "personas"]),
        "por_estado": por_estado.reset_index(),
        "ingreso": ingreso,
        "utilidad": ingreso - asignado,
        "margen": margen(ingreso, asignado),
        "asignaciones": int(a.con_proyecto.sum()),
        "personas_asignadas": int(a.loc[a.con_proyecto, "sk_colaborador"].nunique()),
    }


def margen_por_proyecto(ap):
    g = ap.groupby(["codigo_proyecto", "proyecto", "cliente"], as_index=False).agg(
        personas=("id_colaborador", "count"), costo_mes=("costo_mes", "sum"),
        **{f"ingreso_{t}": (f"ingreso_{t}", "sum") for t in ESCENARIOS})
    for t in ESCENARIOS:
        g[f"margen_{t}"] = margen(g[f"ingreso_{t}"], g.costo_mes)
    bajo = ap.assign(m=margen(ap["ingreso_45"], ap.costo_mes) < META[0]).groupby("codigo_proyecto").m.sum()
    g["personas_bajo_20_a_45"] = g.codigo_proyecto.map(bajo).astype(int)
    return g.sort_values("margen_45")


def margen_por(ap, columna, tarifa):
    g = ap.groupby(columna, as_index=False).agg(personas=("id_colaborador", "count"),
                                                costo_mes=("costo_mes", "sum"),
                                                ingreso=(f"ingreso_{tarifa}", "sum"))
    g["utilidad_mes"] = g.ingreso - g.costo_mes
    g["margen"] = margen(g.ingreso, g.costo_mes)
    return g.sort_values("utilidad_mes")


def top_utilidad(ap, tarifa, n=10):
    t = ap.assign(utilidad_mes=ap[f"ingreso_{tarifa}"] - ap.costo_mes,
                  margen=margen(ap[f"ingreso_{tarifa}"], ap.costo_mes))
    return t.nlargest(n, "utilidad_mes")[["id_colaborador", "puesto", "proyecto", "costo_hora", "utilidad_mes", "margen"]]


def pronostico(a, tarifa, meses=6, desde="2026-12-01"):
    """Asignaciones activas cada mes: ya empezaron (o no tienen fecha de inicio) y no han terminado."""
    ap = con_proyecto(a)
    filas = []
    for inicio in pd.date_range(desde, periods=meses, freq="MS"):
        sk = int(inicio.strftime("%Y%m%d"))
        activas = ap[(ap.sk_fecha_inicio < sk + 100) & ((ap.sk_fecha_fin == -1) | (ap.sk_fecha_fin > sk))]
        filas.append({"mes": inicio, "asignaciones": len(activas),
                      "facturacion": activas[f"ingreso_{tarifa}"].sum(), "costo_equipo": activas.costo_mes.sum()})
    p = pd.DataFrame(filas)
    p["utilidad"] = p.facturacion - p.costo_equipo
    p["etiqueta"] = p.mes.dt.month.map({1: "ene", 2: "feb", 3: "mar", 4: "abr", 5: "may", 6: "jun", 7: "jul",
                                        8: "ago", 9: "sep", 10: "oct", 11: "nov", 12: "dic"}) + " " + p.mes.dt.strftime("%Y")
    return p


def liberaciones(a):
    ap = a[a.con_proyecto].copy()
    conteo = ap.ventana_liberacion.value_counts().reindex(VENTANAS).fillna(0).astype(int).reset_index()
    conteo.columns = ["ventana", "asignaciones"]
    con_fecha = ap[ap.sk_fecha_fin != -1][["id_colaborador", "puesto", "proyecto", "cliente", "fecha_fin",
                                           "dias_para_liberarse", "ventana_liberacion"]].sort_values("fecha_fin")
    return conteo, con_fecha


def dependen_de_una(h):
    av = h[h.nivel_num >= 3]
    n = av.groupby("sk_habilidad").sk_colaborador.nunique()
    unicas = av[av.sk_habilidad.isin(n[n == 1].index)]
    return unicas[["tecnologia", "nombre_completo", "id_colaborador", "puesto", "estado_banca", "nivel"]] \
        .sort_values(["tecnologia", "nombre_completo"])


def sin_especialista(h, catalogo):
    con = set(h.loc[h.nivel_num >= 3, "sk_habilidad"])
    return catalogo[~catalogo.sk_habilidad.isin(con)][["tecnologia", "nombre_completo"]]


def buscar(h, c, tecnologia, habilidades, nivel_min, estados, costo_max):
    x = h[(h.nivel_num >= NIVELES.index(nivel_min) + 1) & h.estado_banca.isin(estados)]
    if tecnologia != "Todas":
        x = x[x.tecnologia == tecnologia]
    if habilidades:
        x = x[x.nombre_completo.isin(habilidades)]
    if x.empty:
        return pd.DataFrame(columns=["id_colaborador", "puesto", "estado_banca", "coincidencias", "cuales", "costo_hora"])
    g = x.groupby("sk_colaborador").agg(coincidencias=("sk_habilidad", "nunique"),
                                        cuales=("descripcion", lambda s: ", ".join(sorted(set(s))[:6])))
    g = g.join(c.set_index("sk_colaborador")[["id_colaborador", "puesto", "estado_banca", "costo_hora"]]).reset_index()
    g = g[g.costo_hora.isna() | (g.costo_hora <= costo_max)]
    return g.sort_values(["coincidencias", "costo_hora"], ascending=[False, True])[
        ["id_colaborador", "puesto", "estado_banca", "coincidencias", "cuales", "costo_hora"]]


def capacidad_sin_facturar(c, a, dedicacion_real, ajustes=None):
    """Costo de la capacidad pagada que no se factura.

    Hoy la app no guarda horas por asignación, así que la dedicación de cada consultor asignado se
    supone de 100% (gerentes 25% por proyecto). dedicacion_real permite simular que en realidad
    trabajan menos horas facturables; ajustes = {id_hecho: dedicación} cambia asignaciones sueltas.
    """
    ap = a[a.con_proyecto].copy()
    ap["ded"] = np.where(ap.dedicacion >= 1, dedicacion_real, ap.dedicacion)
    if ajustes:
        ap["ded"] = ap.id_hecho.map(ajustes).fillna(ap.ded)
    ded = ap.groupby("sk_colaborador").ded.sum().clip(upper=1)
    f = c[c.estado_banca != "No facturable"].copy()
    f["dedicacion_total"] = f.sk_colaborador.map(ded).fillna(0)
    f["capacidad_libre"] = 1 - f.dedicacion_total
    f["costo_libre"] = f.costo_mensual.fillna(0) * f.capacidad_libre
    componentes = pd.DataFrame({
        "concepto": ["En banca (sin proyecto)", "Por confirmar (sin tipo ni proyecto)", "Asignados: horas no facturadas"],
        "costo": [f.loc[f.estado_banca == "En banca", "costo_libre"].sum(),
                  f.loc[f.estado_banca == "Por confirmar", "costo_libre"].sum(),
                  f.loc[f.estado_banca == "Asignado", "costo_libre"].sum()],
        "personas": [int((f.estado_banca == "En banca").sum()), int((f.estado_banca == "Por confirmar").sum()),
                     int(((f.estado_banca == "Asignado") & (f.capacidad_libre > 0.001)).sum())],
    })
    return componentes, ap[["id_hecho", "id_colaborador", "proyecto", "dedicacion", "ded"]]


def campos_faltantes(a):
    s = a.campos_por_revisar.dropna().str.split(", ").explode()
    s = s[s != ""]
    return s.value_counts().rename_axis("campo").reset_index(name="registros")


def cotizar(personas, factor, tc, margen_pct, riesgo_pct, negociacion_pct, tarifa_estandar=None):
    """Método de precio que nos explicó OT: costo + margen + % de riesgo + 2 a 3% para negociar.

    personas: DataFrame con sueldo_total_integrado y horas_mes por integrante.
    Si se da tarifa_estandar (USD/h), el costo sale de esa tarifa en lugar del sueldo de cada persona.
    """
    p = personas.copy()
    if tarifa_estandar:
        p["sueldo_mes"] = tarifa_estandar * tc * p.horas_mes / factor
    else:
        p["sueldo_mes"] = p.sueldo_total_integrado * p.horas_mes / HORAS_MES
    p["costo_mes"] = p.sueldo_mes * factor
    sueldo, costo = p.sueldo_mes.sum(), p.costo_mes.sum()
    con_margen = costo * (1 + margen_pct)
    con_riesgo = con_margen * (1 + riesgo_pct)
    precio = con_riesgo * (1 + negociacion_pct)
    horas = p.horas_mes.sum()
    p["precio_mes"] = p.costo_mes / costo * precio if costo else 0
    p["tarifa_usd_h"] = p.precio_mes / p.horas_mes / tc
    pasos = pd.DataFrame({
        "paso": ["Sueldo integrado", f"Carga administrativa ×{factor:.2f}", f"Margen {margen_pct:.0%}",
                 f"Riesgo {riesgo_pct:.0%}", f"Colchón para negociar {negociacion_pct:.0%}", "Precio al mes"],
        "monto": [sueldo, costo - sueldo, con_margen - costo, con_riesgo - con_margen, precio - con_riesgo, precio],
        "tipo": ["absolute", "relative", "relative", "relative", "relative", "total"],
        "corto": ["Sueldo<br>integrado", f"Carga adm.<br>×{factor:.2f}", f"Margen<br>{margen_pct:.0%}",
                  f"Riesgo<br>{riesgo_pct:.0%}", f"Negociación<br>{negociacion_pct:.0%}", "Precio<br>al mes"],
    })
    return {"detalle": p, "pasos": pasos, "costo": costo, "precio": precio, "horas": horas,
            "tarifa_usd_h": precio / horas / tc if horas else 0,
            "margen_tras_descuento": margen(precio / (1 + negociacion_pct), costo)}


def costo_banca_por_factor(c, factor):
    """Costo mensual de las personas en banca con cada factor administrativo."""
    base = c.loc[c.estado_banca == "En banca", "sueldo_total_integrado"].sum()
    return pd.DataFrame({"factor": list(FACTORES),
                         "costo_banca": [base * f for f in FACTORES],
                         "elegido": [abs(f - factor) < 1e-9 for f in FACTORES]})


# ---------- formato ----------

def mxn(x, corto=True):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "—"
    if corto and abs(x) >= 1e6:
        return f"${x / 1e6:,.2f} M"
    if corto and abs(x) >= 1e4:
        return f"${x / 1e3:,.0f} mil"
    return f"${x:,.0f}"


def pct(x, dec=0):
    return "—" if x is None or pd.isna(x) else f"{x * 100:.{dec}f}%"
