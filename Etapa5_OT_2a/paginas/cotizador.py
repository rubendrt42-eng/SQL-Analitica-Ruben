"""Cotizador: arma el precio de un equipo con el método que nos explicó OT.

Costo de cada consultor + margen + porcentaje de riesgo + 2 o 3% de colchón para la negociación.
El costo base puede salir del sueldo real de cada persona o de una tarifa estándar por consultor.
"""
import dash
from dash import Input, Output, State, callback, dash_table, dcc, html

import datos as D
import graficas as G
import ui

dash.register_page(__name__, path="/cotizador", name="Cotizador", order=3)


def _candidatos(factor):
    """Quién se puede meter a una cotización.

    No basta con es_facturable: el buscador de Operación ofrece por defecto a la gente «Por
    confirmar», y si aquí solo se aceptaran los facturables, esa gente se caía del equipo sin
    avisar al mandarla al cotizador. El corte real es tener el sueldo capturado (sin él la
    cotización daría NaN) y no estar marcado como no facturable.
    """
    f = D.colaboradores(factor)
    f = f[(f.estado_banca != "No facturable") & f.sueldo_total_integrado.notna()].copy()
    # El puesto viene en mayúsculas desde la app de OT; en una etiqueta larga se lee mejor normal.
    puesto = f.puesto.fillna("Sin definir").str.title()
    f["etiqueta"] = f.id_colaborador + " · " + f.estado_banca + " · " + puesto
    return f


def layout(**_):
    f = _candidatos(D.FACTOR)
    return html.Div([
        ui.encabezado("Cotizador",
                      "Así nos explicó OT que arma el precio: el costo de cada consultor, más su margen, "
                      "más un porcentaje de riesgo cuando lo hay, más 2 o 3% para tener espacio en la "
                      "negociación."),
        html.Div(id="cot-kpis"),
        html.Div([
            # ---------- entradas ----------
            html.Div([
                html.Header([html.Div([
                    html.H3("Equipo y supuestos del precio"),
                    html.Div("Los integrantes pueden llegar desde el buscador de talento de Operación.",
                             className="pregunta")])]),
                html.Div([html.Label("Integrantes"),
                          dcc.Dropdown(id="cot-ids", multi=True,
                                       options=[{"label": e, "value": i} for i, e in
                                                zip(f.id_colaborador, f.etiqueta)],
                                       placeholder="Elige a quién va en el equipo")], className="campo"),
                html.Div(dash_table.DataTable(
                    id="cot-tabla", editable=True,
                    columns=[{"name": "ID", "id": "id_colaborador", "editable": False},
                             {"name": "Costo/h", "id": "costo_hora", "editable": False},
                             {"name": "Dedicación %", "id": "dedicacion", "editable": True,
                              "type": "numeric"}],
                    style_cell_conditional=[{"if": {"column_id": c}, "textAlign": "right"}
                                            for c in ("costo_hora", "dedicacion")],
                    **ui.TABLA_INTERACTIVA), style={"marginTop": "12px"}),
                html.Div([
                    html.Div([html.Label("Duración (meses)"),
                              dcc.Input(id="cot-meses", type="number", value=6, min=1, max=36, step=1)],
                             className="campo"),
                    html.Div([html.Label("Margen %"),
                              dcc.Input(id="cot-margen", type="number", value=25, min=0, max=100, step=1)],
                             className="campo"),
                    html.Div([html.Label("Riesgo %"),
                              dcc.Input(id="cot-riesgo", type="number", value=5, min=0, max=30, step=1)],
                             className="campo"),
                    html.Div([html.Label("Negociación %"),
                              dcc.Input(id="cot-negociacion", type="number", value=3, min=0, max=10, step=1)],
                             className="campo"),
                ], className="fila-filtros", style={"marginTop": "14px"}),
                html.Div([html.Label("Costo base"),
                          dcc.RadioItems(id="cot-base", value="sueldo",
                                         options=[{"label": " Sueldo real de cada persona", "value": "sueldo"},
                                                  {"label": " Tarifa estándar por consultor", "value": "estandar"}],
                                         style={"fontSize": "13px", "display": "flex", "gap": "18px",
                                                "flexWrap": "wrap"})], className="campo",
                         style={"marginTop": "6px"}),
                html.Div([html.Label("Tarifa estándar de costo (USD/h)"),
                          dcc.Input(id="cot-estandar", type="number", value=40, min=10, max=150, step=1)],
                         className="campo", id="cot-caja-estandar", style={"display": "none"}),
                html.Div("Meta de OT: margen de 20 a 30%.", className="nota"),
            ], className="tarjeta c5", id="G16_cotizador_entradas"),

            # ---------- resultado ----------
            html.Div(id="cot-salida", className="c7"),
        ], className="rejilla"),
        html.Div(id="cot-desglose"),
        ui.siguiente("/cotizador", "¿Qué datos faltan para que estos números sean más confiables?",
                     "Siguiente: Calidad y captura", "/calidad"),
    ])


@callback(Output("cot-ids", "value"), Input("equipo-cotizador", "data"), Input("supuestos", "data"))
def precargar_equipo(equipo, s):
    """Lo que venga del buscador de talento; si no hay nada, los dos perfiles de Oracle Fusion Cloud en banca
    que usamos de ejemplo en el documento (OTC026 y OTC071)."""
    if equipo:
        return equipo
    s = s or {}
    factor = s.get("factor", D.FACTOR)
    c = D.colaboradores(factor)
    h = D.leer("habilidades")
    res = D.buscar(h, c, "Oracle Fusion Cloud", [], "Avanzado", ["En banca", "Por confirmar"], 2000)
    validos = set(_candidatos(factor).id_colaborador)
    res = res[res.estado_banca == "En banca"]
    return [i for i in res.id_colaborador if i in validos][:2]


@callback(Output("cot-caja-estandar", "style"), Input("cot-base", "value"))
def mostrar_estandar(base):
    return {"marginTop": "6px"} if base == "estandar" else {"display": "none"}


@callback(Output("cot-tabla", "data"), Input("cot-ids", "value"), Input("supuestos", "data"),
          State("cot-tabla", "data"))
def filas_equipo(ids, s, previas):
    """Conserva la dedicación que ya se había editado para quien siga en el equipo."""
    s = s or {}
    f = _candidatos(s.get("factor", D.FACTOR)).set_index("id_colaborador")
    antes = {r["id_colaborador"]: r.get("dedicacion", 100) for r in (previas or [])}
    filas = []
    for i in (ids or []):
        if i in f.index:
            filas.append({"id_colaborador": i,
                          "costo_hora": f"${f.costo_hora[i]:,.0f}" if f.costo_hora[i] == f.costo_hora[i] else "—",
                          "dedicacion": antes.get(i, 100)})
    return filas


@callback(Output("cot-kpis", "children"), Output("cot-salida", "children"),
          Output("cot-desglose", "children"),
          Input("cot-tabla", "data"), Input("cot-meses", "value"), Input("cot-margen", "value"),
          Input("cot-riesgo", "value"), Input("cot-negociacion", "value"), Input("cot-base", "value"),
          Input("cot-estandar", "value"), Input("supuestos", "data"))
def cotizar(filas, meses, margen, riesgo, negociacion, base, estandar, s):
    if not filas:
        return None, html.Div("Agrega al menos una persona al equipo para ver el precio.",
                              className="aviso"), None
    s = s or {}
    factor, tc = s.get("factor", D.FACTOR), s.get("tc", D.TC)
    f = _candidatos(factor).set_index("id_colaborador")
    eq = f.loc[[r["id_colaborador"] for r in filas],
               ["sueldo_total_integrado", "puesto"]].reset_index()
    eq["dedicacion"] = [max(5, min(100, r.get("dedicacion") or 100)) for r in filas]
    eq["horas_mes"] = eq.dedicacion / 100 * D.HORAS_MES

    r = D.cotizar(eq, factor, tc, (margen or 0) / 100, (riesgo or 0) / 100, (negociacion or 0) / 100,
                  estandar if base == "estandar" else None)
    meses = meses or 1

    detalle = r["detalle"].assign(
        horas_mes=r["detalle"].horas_mes.map(lambda v: f"{v:,.0f} h"),
        costo_mes=ui.dinero(r["detalle"].costo_mes),
        precio_mes=ui.dinero(r["detalle"].precio_mes),
        tarifa_usd_h=r["detalle"].tarifa_usd_h.map(lambda v: f"{v:,.1f}"))[
        ["id_colaborador", "horas_mes", "costo_mes", "precio_mes", "tarifa_usd_h"]]

    pasos = r["pasos"].assign(monto=ui.dinero(r["pasos"].monto))[["paso", "monto"]]

    kpis = ui.kpis([
        ("Costo al mes", D.mxn(r["costo"]), f"{len(eq)} personas · {r['horas']:.0f} h"),
        ("Precio al mes", D.mxn(r["precio"]), f"margen {margen}% + riesgo {riesgo}% + {negociacion}%"),
        (f"Precio por {meses} meses", D.mxn(r["precio"] * meses), "valor del proyecto"),
        ("Tarifa promedio", f"{r['tarifa_usd_h']:.1f} USD/h", f"a {tc:.2f} MXN por USD"),
    ])
    cascada = ui.tarjeta(
            "De sueldo a precio",
            f"Equipo de {len(eq)} personas · factor ×{factor:.2f} · "
            f"{'tarifa estándar de costo' if base == 'estandar' else 'sueldo real de cada persona'}",
            ui.grafica(G.cascada(r["pasos"]), "f17"),
            ui.ver_datos(pasos, derecha=("monto",), encabezados={"paso": "Paso", "monto": "Monto"},
                         fuente="dim_colaborador (sueldo_total_integrado)"),
            nota=f"Si el cliente pide el descuento completo de {negociacion}%, el margen sobre costo "
                 f"queda en {D.pct(r['margen_tras_descuento'], 1)}.",
            clase="", id_grafica="G17_cotizador_cascada")
    desglose = html.Div([
            html.Div("Desglose por integrante", className="subtitulo"),
            html.Div(ui.tabla(detalle, derecha=("horas_mes", "costo_mes", "precio_mes", "tarifa_usd_h"),
                              id_col="id_colaborador",
                              encabezados={"id_colaborador": "ID", "horas_mes": "Horas/mes",
                                           "costo_mes": "Costo/mes", "precio_mes": "Precio/mes",
                                           "tarifa_usd_h": "USD/h"}),
                     className="envoltura-tabla completa"),
    ], className="tarjeta", style={"marginTop": "12px"})
    return kpis, cascada, desglose
