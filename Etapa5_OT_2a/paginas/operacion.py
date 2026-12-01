"""Vista de Operación: quién está disponible, quién se libera y qué capacidad se paga sin facturar.

Responde las preguntas 1, 2, 3, 5 y 7 del reto, y la duda que nos puso el socio sobre las
dedicaciones parciales.
"""
import dash
from dash import Input, Output, State, callback, dash_table, dcc, html

import datos as D
import graficas as G
import ui

dash.register_page(__name__, path="/operacion", name="Operación", order=2)

FUENTE_V = "v_asignacion (fact_asignacion con INNER JOIN a sus 6 dimensiones)"
FUENTE_H = "v_habilidad_persona (puente con dim_habilidad y dim_colaborador)"


def _catalogo():
    return D.leer("catalogo")


def layout(**_):
    cat = _catalogo()
    tecnologias = ["Todas"] + sorted(cat.tecnologia.unique())
    return html.Div([
        ui.encabezado("Operación",
                      "Quién está disponible, con qué habilidades, cuándo se libera y cuánta capacidad "
                      "pagada no se está facturando."),
        html.Div(id="op-hallazgos"),
        html.Div(id="op-kpis"),
        html.Div(id="op-arriba", className="rejilla"),

        # ---------- buscador de talento (pregunta 3) ----------
        html.Div([
            html.Header([html.Div([
                html.H3("Buscador de talento"),
                html.Div("Pregunta 3 · quién tiene una habilidad a cierto nivel y cuánto cuesta. "
                         "Selecciona renglones y mándalos al cotizador.", className="pregunta")])]),
            html.Div([
                html.Div([html.Label("Tecnología"),
                          dcc.Dropdown(id="bus-tec", options=tecnologias, value="Oracle Fusion Cloud",
                                       clearable=False)], className="campo"),
                html.Div([html.Label("Habilidades (opcional)"),
                          dcc.Dropdown(id="bus-hab", multi=True, placeholder="Cualquiera de la tecnología")],
                         className="campo"),
                html.Div([html.Label("Nivel mínimo"),
                          dcc.Dropdown(id="bus-nivel", options=D.NIVELES[1:], value="Avanzado",
                                       clearable=False)], className="campo"),
                html.Div([html.Label("Estado"),
                          dcc.Dropdown(id="bus-estado", options=D.ESTADOS, multi=True,
                                       value=["En banca", "Por confirmar"])], className="campo"),
                html.Div([html.Label("Costo máximo por hora"),
                          dcc.Input(id="bus-costo", type="number", value=1200, min=200, max=2000, step=50,
                                    debounce=True)], className="campo"),
            ], className="fila-filtros"),
            html.Div(id="bus-aviso"),
            dash_table.DataTable(
                id="bus-datatable", row_selectable="multi", selected_rows=[], page_size=12,
                columns=[{"name": n, "id": i} for i, n in
                         [("id_colaborador", "ID"), ("puesto", "Puesto"), ("estado_banca", "Estado"),
                          ("coincidencias", "Habilidades que cumple"), ("cuales", "Cuáles"),
                          ("costo_hora", "Costo/h")]],
                style_cell_conditional=[{"if": {"column_id": col}, "textAlign": "right"}
                                        for col in ("coincidencias", "costo_hora")],
                **ui.TABLA_INTERACTIVA),
            html.Div([
                html.Button("Mandar al cotizador", id="bus-enviar", className="boton", disabled=True),
                html.Span(id="bus-pie", className="nota", style={"marginTop": "0"}),
            ], style={"display": "flex", "alignItems": "center", "gap": "12px", "marginTop": "12px",
                      "flexWrap": "wrap"}),
        ], className="tarjeta c12", id="G10_buscador_talento"),

        html.Div(id="op-abajo", className="rejilla", style={"marginTop": "12px"}),

        # ---------- simulador de dedicación (pregunta 7) ----------
        html.Div([
            html.Header([html.Div([
                html.H3("Simulador de dedicación: capacidad pagada que no se factura"),
                html.Div("Pregunta 7 y la duda de OT sobre tiempos parciales. La app no guarda horas por "
                         "asignación, así que hoy se supone que cada consultor asignado trabaja al 100% "
                         "(los gerentes 25% por proyecto).", className="pregunta")])]),
            html.Div([
                html.Div([
                    html.Label("Dedicación real de los consultores asignados",
                               style={"fontSize": "12px", "color": G.TENUE, "fontWeight": "600"}),
                    dcc.Slider(id="sim-ded", min=50, max=100, step=5, value=100,
                               marks={v: f"{v}%" for v in range(50, 101, 10)},
                               tooltip={"placement": "bottom", "always_visible": False}),
                    dcc.Checklist(id="sim-detalle", options=[{"label": " Ajustar asignación por asignación",
                                                              "value": "si"}], value=[],
                                  style={"marginTop": "14px", "fontSize": "13px"}),
                    # La tabla vive siempre en el layout (si la creara un callback, el simulador se
                    # quedaría sin su Input en la primera carga); solo se oculta.
                    html.Div(dash_table.DataTable(
                        id="sim-tabla", editable=True, page_size=8,
                        columns=[{"name": "ID", "id": "id_colaborador", "editable": False},
                                 {"name": "Proyecto", "id": "proyecto", "editable": False},
                                 {"name": "Dedicación %", "id": "ded", "editable": True,
                                  "type": "numeric"}],
                        style_cell_conditional=[{"if": {"column_id": "ded"}, "textAlign": "right"}],
                        **ui.TABLA_INTERACTIVA),
                        id="sim-editor", style={"display": "none"}),
                ], style={"flex": "1 1 290px", "minWidth": "0"}),
                html.Div(id="sim-salida", style={"flex": "2 1 420px", "minWidth": "0"}),
            ], style={"display": "flex", "gap": "26px", "flexWrap": "wrap"}),
        ], className="tarjeta c12", id="G15_simulador_dedicacion", style={"marginTop": "12px"}),

        ui.siguiente("/operacion", "Con esa gente, ¿cuánto cobraríamos por un equipo?",
                     "Siguiente: Cotizador", "/cotizador"),
    ])


# ---------------- KPIs y gráficas que dependen de los supuestos ----------------

@callback(Output("op-hallazgos", "children"), Output("op-kpis", "children"),
          Output("op-arriba", "children"), Output("op-abajo", "children"),
          Input("supuestos", "data"))
def pintar(s):
    s = s or {}
    factor, tarifa, tc = s.get("factor", D.FACTOR), s.get("tarifa", 45), s.get("tc", D.TC)
    c = D.colaboradores(factor)
    a = D.asignaciones(factor, tc)
    ap = D.con_proyecto(a)
    R = D.resumen(factor, tc, tarifa)
    cat = _catalogo()
    h = D.leer("habilidades")
    conteo, con_fecha = D.liberaciones(a)
    unicas = D.dependen_de_una(h)
    multi = ap.groupby("id_colaborador").agg(proyectos=("id_hecho", "count"),
                                             dedicacion=("dedicacion", "sum"))
    en_90 = int(conteo[conteo.ventana.isin(["0 a 30 días", "31 a 60 días", "61 a 90 días"])].asignaciones.sum())
    sin_fin = int(conteo[conteo.ventana.isin(["Indefinida", "Sin fecha de fin"])].asignaciones.sum())

    # ---------- lo que hay que saber antes de mirar una gráfica ----------
    personas_unicas = unicas[["id_colaborador", "estado_banca"]].drop_duplicates()
    en_banca_unicas = int((personas_unicas.estado_banca == "En banca").sum())
    sin_proyecto = c[c.estado_banca.isin(["En banca", "Por confirmar"])].copy()
    sin_proyecto["tec"] = sin_proyecto.tecnologia_principal.fillna("Sin habilidades avanzadas")
    de_oracle = int(sin_proyecto.tec.str.contains("Oracle", na=False).sum())
    sin_avanzadas = int((sin_proyecto.tec == "Sin habilidades avanzadas").sum())
    hallazgos = ui.hallazgos([
        (f"OT no sabe cuándo se libera casi el {sin_fin / R['asignaciones']:.0%} de su gente",
         f"{sin_fin} de {R['asignaciones']}",
         f"asignaciones son indefinidas o no tienen fecha de fin; solo {en_90} terminan en los "
         "próximos 90 días."),
        (f"{unicas.nombre_completo.nunique()} habilidades dependen de una sola persona",
         f"{en_banca_unicas} de {len(personas_unicas)}",
         "de esas personas están en banca: se pueden proponer ya, pero si se van, OT pierde ese "
         "conocimiento."),
        ("La banca está partida en dos",
         f"{de_oracle} de {len(sin_proyecto)}",
         f"personas sin proyecto son de Oracle, lo que OT vende; de otras {sin_avanzadas} no "
         "sabemos qué saben porque no tienen habilidades avanzadas registradas."),
    ])

    kpis = ui.kpis([
        ("Asignaciones activas", str(R["asignaciones"]), f"{R['personas_asignadas']} personas"),
        ("Se liberan en 90 días", str(en_90), "según su fecha de fin"),
        ("Sin fecha de fin", str(sin_fin), f"de {R['asignaciones']} asignaciones"),
        ("Habilidad en 1 persona", str(unicas.nombre_completo.nunique()),
         f"{unicas.id_colaborador.nunique()} personas las tienen"),
        ("En 2 o más proyectos", str(int((multi.proyectos > 1).sum())),
         "nadie pasa de 100%" if (multi.dedicacion <= 1).all() else "hay sobreasignación"),
    ])

    g08 = ui.tarjeta(
        "¿Cuándo se liberan las asignaciones?", "Pregunta 5 · ventana contada desde la fecha de corte",
        ui.grafica(G.liberaciones(conteo), "f08"),
        ui.ver_datos(conteo, derecha=("asignaciones",),
                     encabezados={"ventana": "Ventana", "asignaciones": "Asignaciones"},
                     fuente="v_asignacion (ventana_liberacion de dim_detalle_asignacion)"),
        clase="c5", id_grafica="G08_liberaciones")

    t_fecha = con_fecha.assign(dias_para_liberarse=ui.entero(con_fecha.dias_para_liberarse))[
        ["id_colaborador", "proyecto", "cliente", "fecha_fin", "dias_para_liberarse", "ventana_liberacion"]]
    g09 = ui.tarjeta(
        "Quién se libera y cuándo", "Pregunta 5 · solo las asignaciones que tienen fecha de fin",
        ui.grafica(G.linea_de_tiempo(con_fecha, D.CORTE), "f09"),
        ui.ver_datos(t_fecha, derecha=("dias_para_liberarse",), id_col="id_colaborador",
                     encabezados={"id_colaborador": "ID", "proyecto": "Proyecto", "cliente": "Cliente",
                                  "fecha_fin": "Termina", "dias_para_liberarse": "Días",
                                  "ventana_liberacion": "Ventana"}, fuente=FUENTE_V),
        clase="c7", id_grafica="G09_quien_se_libera")

    g11 = ui.tarjeta(
        "Habilidades que dependen de una sola persona",
        "Pregunta 2 · nivel Avanzado o Experto que solo tiene un colaborador",
        ui.grafica(G.unica_persona(unicas), "f11"),
        ui.ver_datos(unicas, id_col="id_colaborador",
                     encabezados={"tecnologia": "Tecnología", "nombre_completo": "Habilidad",
                                  "id_colaborador": "ID", "puesto": "Puesto", "estado_banca": "Estado",
                                  "nivel": "Nivel"}, fuente=FUENTE_H),
        nota=f"Además, {len(D.sin_especialista(h, cat))} habilidades del catálogo no las tiene nadie en "
             "nivel avanzado o experto.",
        clase="c6", id_grafica="G11_habilidad_una_persona")

    fig12, t12 = G.habilidades_por_estado(c)
    g12 = ui.tarjeta(
        "¿Los de la banca están menos preparados?",
        "Habilidades avanzadas o expertas por persona, según su estado",
        ui.grafica(fig12, "f12"),
        ui.ver_datos(t12.assign(promedio=t12.promedio.map(lambda v: f"{v:.1f}")),
                     derecha=("promedio", "personas", "sin_ninguna"),
                     encabezados={"estado_banca": "Estado", "promedio": "Promedio",
                                  "personas": "Personas", "sin_ninguna": "Sin ninguna"},
                     fuente="dim_colaborador (n_avanzado_experto)"),
        nota="Es al revés de lo que esperábamos: la banca tiene más habilidades avanzadas en promedio "
             "que los asignados. La muestra es chica, así que lo tomamos como una pista, no como prueba.",
        clase="c6", id_grafica="G12_habilidades_por_estado")

    fact = c[c.es_facturable == 1].sort_values("costo_hora", ascending=False)
    t13 = fact.assign(costo_hora=ui.dinero(fact.costo_hora))[
        ["id_colaborador", "tipo_colaborador", "estado_banca", "costo_hora"]]
    g13 = ui.tarjeta(
        "Costo por hora de cada persona facturable",
        "Pregunta 1 · cada punto es una persona; las líneas punteadas son las tarifas de venta en pesos",
        ui.grafica(G.costo_hora(c, tc), "f13"),
        ui.ver_datos(t13, derecha=("costo_hora",), id_col="id_colaborador",
                     encabezados={"id_colaborador": "ID", "tipo_colaborador": "Tipo",
                                  "estado_banca": "Estado", "costo_hora": "Costo/h"},
                     fuente="dim_colaborador"),
        nota="El color es el estado. Quien queda a la derecha de una línea cuesta más de lo que se "
             "cobraría a esa tarifa.",
        clase="c6", id_grafica="G13_costo_por_hora")

    fig14, t14 = G.banca_por_tecnologia(c)
    g14 = ui.tarjeta(
        "¿Qué saben hacer los que no tienen proyecto?",
        "Tecnología principal de las personas en banca y por confirmar",
        ui.grafica(fig14, "f14"),
        ui.ver_datos(t14, derecha=[x for x in t14.columns if x != "tecnologia_principal"],
                     encabezados={"tecnologia_principal": "Tecnología principal", "total": "Total"},
                     fuente="dim_colaborador (tecnologia_principal)"),
        clase="c6", id_grafica="G14_banca_por_tecnologia")

    return hallazgos, kpis, [g08, g09], [g11, g12, g13, g14]


# ---------------- buscador de talento ----------------

@callback(Output("bus-hab", "options"), Input("bus-tec", "value"))
def opciones_habilidad(tec):
    cat = _catalogo()
    return sorted(cat[cat.tecnologia == tec].nombre_completo) if tec != "Todas" \
        else sorted(cat.nombre_completo)


@callback(Output("bus-datatable", "data"), Output("bus-datatable", "selected_rows"),
          Output("bus-aviso", "children"), Output("bus-pie", "children"),
          Input("bus-tec", "value"), Input("bus-hab", "value"), Input("bus-nivel", "value"),
          Input("bus-estado", "value"), Input("bus-costo", "value"), Input("supuestos", "data"))
def buscar(tec, habs, nivel, estados, costo, s):
    s = s or {}
    c = D.colaboradores(s.get("factor", D.FACTOR))
    h = D.leer("habilidades")
    res = D.buscar(h, c, tec or "Todas", habs or [], nivel or "Avanzado",
                   estados or D.ESTADOS, costo or 2000)
    if res.empty:
        aviso = html.Div("Nadie cumple con estos filtros. Prueba bajando el nivel mínimo o "
                         "ampliando los estados.", className="aviso")
        return [], [], aviso, ""
    datos = res.assign(costo_hora=res.costo_hora.map(lambda v: "—" if v != v else f"${v:,.0f}"))
    return datos.to_dict("records"), [], None, f"{len(res)} personas encontradas"


@callback(Output("bus-enviar", "disabled"), Input("bus-datatable", "selected_rows"))
def activar_envio(filas):
    return not filas


@callback(Output("equipo-cotizador", "data"), Output("url", "pathname"),
          Input("bus-enviar", "n_clicks"),
          State("bus-datatable", "selected_rows"), State("bus-datatable", "data"),
          prevent_initial_call=True)
def mandar_al_cotizador(n, filas, datos):
    if not n or not filas:
        raise dash.exceptions.PreventUpdate
    return [datos[i]["id_colaborador"] for i in filas], "/cotizador"


# ---------------- simulador de dedicación ----------------

@callback(Output("sim-editor", "style"), Input("sim-detalle", "value"))
def mostrar_editor(detalle):
    """La tabla siempre está montada (si no, el callback del simulador se queda sin su Input);
    lo único que cambia es si se ve."""
    return {"marginTop": "10px"} if "si" in (detalle or []) else {"display": "none"}


@callback(Output("sim-tabla", "data"), Input("sim-ded", "value"), Input("supuestos", "data"))
def editor_dedicacion(real, s):
    s = s or {}
    c = D.colaboradores(s.get("factor", D.FACTOR))
    a = D.asignaciones(s.get("factor", D.FACTOR), s.get("tc", D.TC))
    _, tabla = D.capacidad_sin_facturar(c, a, (real or 100) / 100)
    tabla = tabla.assign(ded=(tabla.ded * 100).round(0))
    return tabla[["id_hecho", "id_colaborador", "proyecto", "ded"]].to_dict("records")


@callback(Output("sim-salida", "children"),
          Input("sim-ded", "value"), Input("supuestos", "data"), Input("sim-detalle", "value"),
          Input("sim-tabla", "data"))
def simular(real, s, detalle, filas):
    s = s or {}
    factor, tc = s.get("factor", D.FACTOR), s.get("tc", D.TC)
    c = D.colaboradores(factor)
    a = D.asignaciones(factor, tc)
    ap = D.con_proyecto(a)
    nomina = c.costo_mensual.sum()
    ajustes = None
    if "si" in (detalle or []) and filas:
        ajustes = {f["id_hecho"]: (f["ded"] or 0) / 100 for f in filas}
    comp, _ = D.capacidad_sin_facturar(c, a, (real or 100) / 100, ajustes)
    cada_10 = ap[ap.dedicacion >= 1].costo_mes.sum() * 0.10
    return html.Div([
        ui.kpis([("Capacidad pagada sin facturar al mes", D.mxn(comp.costo.sum()),
                  f"{comp.costo.sum() / nomina:.0%} de la nómina")]),
        ui.grafica(G.capacidad(comp), "f15"),
        html.Div(f"Con 100% solo se ve la banca. Cada 10 puntos que baje la dedicación real de los "
                 f"asignados suman cerca de {D.mxn(cada_10)} al mes que hoy no se ven. Por eso "
                 "proponemos capturar horas por asignación.", className="nota"),
        ui.ver_datos(comp.assign(costo=ui.dinero(comp.costo)), derecha=("costo", "personas"),
                     encabezados={"concepto": "Concepto", "costo": "Costo al mes", "personas": "Personas"},
                     fuente="dim_colaborador y v_asignacion"),
    ])
