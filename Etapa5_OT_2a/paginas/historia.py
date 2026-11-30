"""Historia: los siete hallazgos del reto, en orden, cada uno con su gráfica.

Es la lectura guiada del tablero: cada paso es un titular con el hallazgo, la cifra que lo sostiene,
tres o cuatro líneas de explicación, una gráfica y un botón para ir a la vista donde se puede
revisar a detalle. Al final, las conclusiones.
"""
import dash
from dash import ALL, Input, Output, State, callback, ctx, dcc, html

import datos as D
import graficas as G
import ui

dash.register_page(__name__, path="/historia", name="Historia", order=1)
dash.register_page("inicio_historia", path="/", name="Inicio", order=0, layout=lambda **_: dcc.Location(
    pathname="/historia", id="ir-a-historia"))

DESTINOS = {"direccion": "Dirección", "operacion": "Operación", "calidad": "Calidad y captura"}
N_PASOS = 7


def layout(**_):
    return html.Div([
        ui.encabezado("La historia en siete pasos",
                      "Lo que encontramos en los datos de OT, en orden: dónde se va el dinero, quién está "
                      "disponible y qué hace falta capturar para medir mejor."),
        dcc.Store(id="paso-actual", data=0),
        html.Div(id="paso-contenido"),
        # La navegación vive en el layout, no la crea un callback: si no, en la primera carga
        # los botones todavía no existen y el callback que los escucha truena.
        html.Div([
            html.Button("← Anterior", id="paso-anterior", className="boton secundario"),
            html.Div([html.Button(str(j + 1), id={"tipo": "punto", "i": j}, className="punto")
                      for j in range(N_PASOS)], className="puntos"),
            html.Button("Siguiente →", id="paso-siguiente", className="boton secundario"),
        ], className="pasos-barra"),
        html.Div(id="paso-conclusiones"),
    ])


def _pasos(factor, tarifa, tc):
    c = D.colaboradores(factor)
    a = D.asignaciones(factor, tc)
    ap = D.con_proyecto(a)
    R = D.resumen(factor, tc, tarifa)
    p = D.pronostico(a, tarifa)
    fb = D.costo_banca_por_factor(c, factor)
    gproy = D.margen_por_proyecto(ap)
    fig_hab, th = G.habilidades_por_estado(c)
    fig_tec, tt = G.banca_por_tecnologia(c)
    faltan = D.campos_faltantes(a)

    prom = th.set_index("estado_banca").promedio
    pe = R["por_estado"].set_index("estado_banca")
    sin_proy = R["nomina"] - pe.loc["Asignado", "costo"]
    oracle = tt[tt.tecnologia_principal.str.contains("Oracle", na=False)].total.sum()
    sin_av = tt[tt.tecnologia_principal == "Sin habilidades avanzadas"].total.sum()
    m45 = D.margen(ap[f"ingreso_{tarifa}"], ap.costo_mes)
    bajo = ap[m45 < D.META[0]].id_colaborador.nunique()
    bajo_ai = ap[(m45 < D.META[0]) & (ap.proyecto == "Asignación indefinida")].id_colaborador.nunique()
    perdida = ap[m45 < 0].id_colaborador.nunique()
    caida = p.facturacion.iloc[0] - p.facturacion.iloc[1]

    return [
        ("La mitad de la nómina no está trabajando en un proyecto", D.mxn(sin_proy),
         f"al mes ({sin_proy / R['nomina']:.0%}) se va en personas sin proyecto",
         f"OT paga {D.mxn(R['nomina'])} al mes en sueldos integrados con su factor de ×{factor:.2f}. De eso, "
         f"{D.mxn(pe.loc['Asignado', 'costo'])} es de las {int(pe.loc['Asignado', 'personas'])} personas que "
         f"tienen proyecto. El resto se va en la banca ({D.mxn(R['banca'])}), en "
         f"{R['por_confirmar_personas']} personas que no sabemos si son consultores "
         f"({D.mxn(R['por_confirmar'])}) y en personal que no factura.",
         G.nomina_por_estado(R["por_estado"]), "direccion"),

        (f"La banca cuesta {D.mxn(R['banca'])} cada mes", str(R["banca_personas"]),
         "personas facturables sin proyecto",
         f"Con el 25% de costo administrativo que nos confirmó OT, la banca pasó de "
         f"{D.mxn(fb.costo_banca.iloc[0])} (con el ×1.20 que usábamos en la primera parte) a "
         f"{D.mxn(fb.costo_banca.iloc[1])}. En promedio, cada persona en banca cuesta "
         f"{D.mxn(R['banca'] / R['banca_personas'])} al mes sin generar ingreso.",
         G.factor_banca(fb), "direccion"),

        ("La banca está partida en dos", f"{int(sin_av)} de {int(tt.total.sum())}",
         "personas sin proyecto no tienen ninguna habilidad avanzada registrada",
         f"Entre las personas en banca o por confirmar, {int(oracle)} tienen como tecnología principal "
         "Oracle (EBS o Cloud), que es justo lo que OT vende, y otras tienen Plataformas Tecnológicas. "
         f"Esas se pueden proponer ya. De las otras {int(sin_av)} no sabemos qué saben porque su matriz "
         "de habilidades está vacía o solo tiene niveles básicos: es un problema de captura, no "
         "necesariamente de talento.",
         fig_tec, "operacion"),

        ("Y no son los menos preparados", f"{prom['En banca']:.1f}",
         f"habilidades avanzadas en promedio en banca, contra {prom['Asignado']:.1f} de los asignados",
         "Esperábamos que la banca fuera gente con menos experiencia, pero es al revés: en promedio "
         "tienen más habilidades avanzadas o expertas registradas que los asignados. El promedio lo "
         "jalan los que sí tienen su matriz completa (algunos con más de 15), así que el problema no "
         "parece ser de preparación sino de asignación. La muestra es chica y la relación es débil, "
         "por eso lo tomamos como una pista.",
         fig_hab, "operacion"),

        (f"A {tarifa} USD/h los proyectos pasan la meta, pero no todas las personas", str(bajo),
         f"personas quedan debajo de 20% de margen a {tarifa} USD/h",
         "Todos los proyectos con costo capturado quedan arriba de la meta de 20 a 30%. El que menos "
         f"deja es la asignación indefinida, que también es el más grande: ahí están {bajo_ai} de las "
         f"{bajo} personas que quedan debajo de 20%, y {perdida} cuesta más de lo que se cobra a "
         f"{tarifa} USD/h. A 40 USD/h el margen se aprieta todavía más.",
         G.margen_por_proyecto(gproy), "direccion"),

        (f"Lo que viene: la facturación baja en {p.etiqueta.iloc[1]}", D.mxn(caida), "menos al mes",
         f"En {p.etiqueta.iloc[0]} hay {p.asignaciones.iloc[0]} asignaciones activas y en "
         f"{p.etiqueta.iloc[1]} quedan {p.asignaciones.iloc[1]}, porque tres terminan el 1 de enero. "
         "Como la mayoría no tiene fecha de fin, el pronóstico supone que siguen; con fechas reales "
         "podría bajar más.",
         G.pronostico(p), "direccion"),

        ("Para medir mejor hacen falta datos", D.pct((a.semaforo == "Verde").mean()),
         "de los registros está completo",
         f"Al rol y al puesto les faltan datos en {int(faltan.registros.iloc[0])} registros y a las "
         f"habilidades en {int(faltan.set_index('campo').registros.get('habilidades', 0))}. Además la "
         "app no guarda horas por asignación ni tarifa de venta. En «Calidad y captura» proponemos qué "
         "campos volver obligatorios y en qué pantalla capturar lo que falta.",
         G.campos(faltan), "calidad"),
    ], R


@callback(Output("paso-contenido", "children"), Output("paso-conclusiones", "children"),
          Input("paso-actual", "data"), Input("supuestos", "data"))
def pintar(i, s):
    s = s or {}
    factor, tarifa, tc = s.get("factor", D.FACTOR), s.get("tarifa", 45), s.get("tc", D.TC)
    pasos, R = _pasos(factor, tarifa, tc)
    i = max(0, min(int(i or 0), len(pasos) - 1))
    titular, cifra, pie, texto, fig, destino = pasos[i]

    tarjeta = html.Div([
        html.Div([
            html.Div([
                html.Div(f"Paso {i + 1} de {len(pasos)}", className="cuenta"),
                html.H2(titular, className="titular"),
                html.Div(cifra, className="cifra"),
                html.Div(pie, className="cifra-pie"),
                html.P(texto, className="parrafo"),
                dcc.Link(f"Ver en {DESTINOS[destino]}", href=f"/{destino}", className="boton secundario",
                         style={"display": "inline-block"}),
            ]),
            ui.grafica(fig, f"f-historia-{i}"),
        ], className="paso-rejilla"),
    ], className="paso", id=f"H{i + 1}")

    conclusiones = None
    if i == len(pasos) - 1:
        conclusiones = html.Div([
            html.Header([html.Div([html.H3("Conclusiones")])]),
            html.Ul([html.Li(t) for t in [
                f"Antes de contratar, buscar en la banca: hay {R['banca_personas']} personas con perfil "
                f"Oracle que cuestan {D.mxn(R['banca'])} al mes.",
                "Revisar los márgenes de la asignación indefinida: es el proyecto más grande y el de "
                "menor margen.",
                f"Definir el tipo de los {R['por_confirmar_personas']} colaboradores por confirmar: si "
                "son consultores, la banca real es mayor.",
                "Capturar horas y tarifa por asignación para medir utilización y margen reales, no "
                "escenarios.",
                "Volver obligatorios rol, puesto, fechas y habilidades en las pantallas de captura.",
            ]]),
        ], className="tarjeta conclusiones", id="H8_conclusiones", style={"marginTop": "12px"})

    return tarjeta, conclusiones


@callback(Output("paso-anterior", "disabled"), Output("paso-siguiente", "disabled"),
          Output({"tipo": "punto", "i": ALL}, "className"), Input("paso-actual", "data"))
def marcar_paso(i):
    i = max(0, min(int(i or 0), N_PASOS - 1))
    return i == 0, i == N_PASOS - 1, ["punto activo" if j == i else "punto" for j in range(N_PASOS)]


@callback(Output("paso-actual", "data"),
          Input("paso-anterior", "n_clicks"), Input("paso-siguiente", "n_clicks"),
          Input({"tipo": "punto", "i": ALL}, "n_clicks"),
          State("paso-actual", "data"), prevent_initial_call=True)
def mover(a, si, puntos, actual):
    actual = int(actual or 0)
    quien = ctx.triggered_id
    if quien == "paso-anterior":
        return max(0, actual - 1)
    if quien == "paso-siguiente":
        return min(N_PASOS - 1, actual + 1)
    if isinstance(quien, dict) and quien.get("tipo") == "punto":
        # Dash dispara este callback al crear los botones; solo hacemos caso a un clic de verdad.
        if not ctx.triggered[0]["value"]:
            raise dash.exceptions.PreventUpdate
        return quien["i"]
    raise dash.exceptions.PreventUpdate
