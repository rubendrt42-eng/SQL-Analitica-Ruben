"""Vista de Dirección: en qué se va la nómina y qué margen deja cada proyecto.

Responde las preguntas 4, 6, 8, 9, 10 y 11 del reto.
"""
import dash
from dash import Input, Output, callback, html

import datos as D
import graficas as G
import ui

dash.register_page(__name__, path="/direccion", name="Dirección", order=2)

FUENTE_V = "v_asignacion (fact_asignacion con INNER JOIN a sus 6 dimensiones)"
FUENTE_C = "dim_colaborador (sueldo_total_integrado × factor)"


def layout(**_):
    return html.Div([
        ui.encabezado("Dirección",
                      "Dónde se va la nómina cada mes, qué margen deja cada proyecto y cuánto se espera facturar."),
        html.Div(id="dir-kpis"),
        html.Div(id="dir-cuerpo", className="rejilla"),
    ])


@callback(Output("dir-kpis", "children"), Output("dir-cuerpo", "children"),
          Input("supuestos", "data"))
def pintar(s):
    s = s or {}
    factor = s.get("factor", D.FACTOR)
    tarifa = s.get("tarifa", 45)
    tc = s.get("tc", D.TC)

    c = D.colaboradores(factor)
    a = D.asignaciones(factor, tc)
    ap = D.con_proyecto(a)
    R = D.resumen(factor, tc, tarifa)
    p = D.pronostico(a, tarifa)
    fb = D.costo_banca_por_factor(c, factor)
    gproy = D.margen_por_proyecto(ap)
    gcli = D.margen_por(ap, "cliente", tarifa)
    gtipo = D.margen_por(ap, "tipo_proyecto", tarifa)
    t10 = D.top_utilidad(ap, tarifa)

    kpis = ui.kpis([
        ("Nómina mensual", D.mxn(R["nomina"]), f"sueldo integrado ×{factor:.2f}"),
        ("En proyectos", D.pct(R["pct_asignado"], 1), "costo asignado ÷ nómina"),
        ("Costo de la banca", D.mxn(R["banca"]), f"{R['banca_personas']} personas sin proyecto"),
        (f"Facturación {p.etiqueta.iloc[0]}", D.mxn(p.facturacion.iloc[0]), f"a {tarifa} USD/h"),
        ("Margen asignado", D.pct(R["margen"]), f"utilidad {D.mxn(R['utilidad'])} al mes"),
    ])

    # --- G01 nómina por estado ---
    t_est = R["por_estado"].copy()
    t_est = t_est.assign(costo=ui.dinero(t_est.costo),
                         parte=ui.porcentaje(R["por_estado"].costo / R["por_estado"].costo.sum(), 1))
    g01 = ui.tarjeta(
        "¿En qué se va la nómina cada mes?",
        "Preguntas 4 y 6 · costo mensual por estado de la persona (entre paréntesis, cuántas son)",
        ui.grafica(G.nomina_por_estado(R["por_estado"]), "f01"),
        ui.ver_datos(t_est, derecha=("personas", "costo", "parte"),
                     encabezados={"estado_banca": "Estado", "personas": "Personas",
                                  "costo": "Costo mensual", "parte": "Parte de la nómina"},
                     fuente=FUENTE_C),
        clase="c7", id_grafica="G01_nomina_por_estado")

    # --- G02 banca por factor ---
    t_fb = fb.assign(factor=fb.factor.map(lambda f: f"×{f:.2f}"), costo_banca=ui.dinero(fb.costo_banca),
                     elegido=fb.elegido.map({True: "Sí", False: ""}))
    sube = fb.costo_banca.iloc[1] - fb.costo_banca.iloc[0]
    g02 = ui.tarjeta(
        "La banca con el factor que usa OT",
        f"Costo mensual de las {R['banca_personas']} personas en banca según el factor administrativo",
        ui.grafica(G.factor_banca(fb), "f02"),
        ui.ver_datos(t_fb, derecha=("costo_banca",),
                     encabezados={"factor": "Factor", "costo_banca": "Costo de la banca",
                                  "elegido": "Elegido"}, fuente="dim_colaborador"),
        nota=f"Pasar de ×1.20 a ×1.25 sube la banca {D.mxn(sube)} al mes.",
        clase="c5", id_grafica="G02_banca_por_factor")

    # --- G03 margen por proyecto ---
    t_pro = gproy.assign(costo_mes=ui.dinero(gproy.costo_mes),
                         margen_40=ui.porcentaje(gproy.margen_40),
                         margen_45=ui.porcentaje(gproy.margen_45),
                         margen_50=ui.porcentaje(gproy.margen_50))[
        ["codigo_proyecto", "proyecto", "cliente", "personas", "costo_mes",
         "margen_40", "margen_45", "margen_50", "personas_bajo_20_a_45"]]
    g03 = ui.tarjeta(
        "Margen de cada proyecto en los tres escenarios de tarifa",
        "Pregunta 8 · (ingreso − costo) ÷ costo; la franja gris es la meta de OT, 20 a 30%",
        ui.grafica(G.margen_por_proyecto(gproy), "f03"),
        ui.ver_datos(t_pro, derecha=("personas", "costo_mes", "margen_40", "margen_45", "margen_50",
                                     "personas_bajo_20_a_45"),
                     encabezados={"codigo_proyecto": "Código", "proyecto": "Proyecto", "cliente": "Cliente",
                                  "personas": "Personas", "costo_mes": "Costo al mes",
                                  "margen_40": "40 USD/h", "margen_45": "45 USD/h", "margen_50": "50 USD/h",
                                  "personas_bajo_20_a_45": "Personas bajo 20% a 45 USD/h"},
                     fuente=FUENTE_V),
        nota="Solo aparecen los proyectos cuyas personas tienen el sueldo capturado.",
        clase="c12", id_grafica="G03_margen_por_proyecto")

    def card_utilidad(g, col, titulo, clase, id_g):
        t = g.assign(costo_mes=ui.dinero(g.costo_mes), ingreso=ui.dinero(g.ingreso),
                     utilidad_mes=ui.dinero(g.utilidad_mes), margen=ui.porcentaje(g.margen))
        return ui.tarjeta(
            titulo, f"Pregunta 9 · escenario {tarifa} USD/h",
            ui.grafica(G.utilidad_por(g, col), f"f_{col}"),
            ui.ver_datos(t, derecha=("personas", "costo_mes", "ingreso", "utilidad_mes", "margen"),
                         encabezados={col: titulo.split(" por ")[-1].capitalize(), "personas": "Personas",
                                      "costo_mes": "Costo al mes", "ingreso": "Ingreso",
                                      "utilidad_mes": "Utilidad al mes", "margen": "Margen"},
                         fuente=FUENTE_V),
            clase=clase, id_grafica=id_g)

    g04 = card_utilidad(gcli, "cliente", "Utilidad mensual por cliente", "c6", "G04_utilidad_por_cliente")
    g05 = card_utilidad(gtipo, "tipo_proyecto", "Utilidad mensual por tipo de proyecto", "c6",
                        "G05_utilidad_por_tipo")

    # --- G06 pronóstico ---
    t_p = p.assign(facturacion=ui.dinero(p.facturacion), costo_equipo=ui.dinero(p.costo_equipo),
                   utilidad=ui.dinero(p.utilidad))[["etiqueta", "asignaciones", "facturacion",
                                                    "costo_equipo", "utilidad"]]
    g06 = ui.tarjeta(
        "Facturación esperada contra el costo del equipo",
        f"Pregunta 11 · asignaciones activas cada mes a {tarifa} USD/h",
        ui.grafica(G.pronostico(p), "f06"),
        ui.ver_datos(t_p, derecha=("asignaciones", "facturacion", "costo_equipo", "utilidad"),
                     encabezados={"etiqueta": "Mes", "asignaciones": "Asignaciones",
                                  "facturacion": "Facturación", "costo_equipo": "Costo del equipo",
                                  "utilidad": "Utilidad"},
                     fuente="v_asignacion (fechas de inicio y fin de dim_fecha)"),
        nota="Las asignaciones sin fecha de fin se toman como indefinidas; por eso las barras casi no bajan.",
        clase="c7", id_grafica="G06_facturacion_esperada")

    # --- G07 top 10 ---
    t_top = t10.assign(costo_hora=ui.dinero(t10.costo_hora), utilidad_mes=ui.dinero(t10.utilidad_mes),
                       margen=ui.porcentaje(t10.margen))[
        ["id_colaborador", "proyecto", "costo_hora", "utilidad_mes", "margen"]]
    g07 = ui.tarjeta(
        "Los 10 consultores que más utilidad dejan",
        f"Pregunta 10 · escenario {tarifa} USD/h",
        html.Div(ui.tabla(t_top, derecha=("costo_hora", "utilidad_mes", "margen"), id_col="id_colaborador",
                          encabezados={"id_colaborador": "ID", "proyecto": "Proyecto",
                                       "costo_hora": "Costo/h", "utilidad_mes": "Utilidad al mes",
                                       "margen": "Margen"}), className="envoltura-tabla completa"),
        nota="Como el escenario usa la misma tarifa para todos, el orden sigue el costo por hora de "
             "cada quien. Para un orden real hace falta la tarifa que se cobra por perfil.",
        clase="c5", id_grafica="G07_top10_utilidad")

    return kpis, [g01, g02, g03, g04, g05, g06, g07]
