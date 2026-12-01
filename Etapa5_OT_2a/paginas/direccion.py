"""Vista de Dirección: en qué se va el dinero cada mes y qué deja cada proyecto.

Es la portada del tablero y está escrita para que la lea la Dirección de OT: arriba van los
hallazgos en una línea, y abajo las gráficas que los sostienen. Responde las preguntas 4, 6, 8,
9, 10 y 11 del reto.
"""
import dash
from dash import Input, Output, callback, html

import datos as D
import graficas as G
import ui

dash.register_page(__name__, path="/direccion", name="Dirección", order=1)

FUENTE_V = "v_asignacion (fact_asignacion con INNER JOIN a sus 6 dimensiones)"
FUENTE_C = "dim_colaborador (sueldo_total_integrado × factor)"


def layout(**_):
    return html.Div([
        ui.encabezado("Dirección",
                      "Qué cuesta el equipo cada mes, qué deja cada proyecto y cuánto se espera "
                      "facturar."),
        html.Div(id="dir-hallazgos"),
        html.Div(id="dir-kpis"),
        html.Div(id="dir-cuerpo", className="rejilla"),
        ui.siguiente("/direccion",
                     "Ya vimos cuánto cuesta la banca. Ahora: quién está libre, qué sabe hacer y "
                     "cuándo se libera.",
                     "Siguiente: Operación", "/operacion"),
    ])


@callback(Output("dir-hallazgos", "children"), Output("dir-kpis", "children"),
          Output("dir-cuerpo", "children"), Input("supuestos", "data"))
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

    # ---------- lo que hay que saber antes de mirar una gráfica ----------
    peor = gproy.iloc[0]
    caida = p.facturacion.iloc[0] - p.facturacion.iloc[1]
    menos = int(p.asignaciones.iloc[0] - p.asignaciones.iloc[1])
    hallazgos = ui.hallazgos([
        (f"{R['banca_personas']} personas no tienen proyecto",
         D.mxn(R["banca"]),
         f"al mes, el {R['banca'] / R['nomina']:.0%} de la nómina. Antes de contratar para un "
         "proyecto nuevo, conviene buscar aquí primero."),
        ("Todos los proyectos pasan la meta de margen",
         D.pct(peor.margen_40),
         f"deja el más apretado, «{peor.proyecto}», aun cobrando la tarifa más baja de 40 USD/h. "
         f"La meta de OT es de 20 a 30%."),
        (f"La facturación baja en {p.etiqueta.iloc[1]}",
         D.mxn(caida),
         f"menos al mes, porque terminan {menos} asignaciones y hoy no hay con qué reponerlas."
         if menos > 0 else "menos al mes según las fechas de fin capturadas."),
    ])

    kpis = ui.kpis([
        ("Nómina al mes", D.mxn(R["nomina"]), f"sueldo integrado ×{factor:.2f}"),
        ("Está en proyectos", D.pct(R["pct_asignado"], 1), "del costo del equipo"),
        ("Cuesta la banca", D.mxn(R["banca"]), f"{R['banca_personas']} personas sin proyecto"),
        (f"Se facturará en {p.etiqueta.iloc[0]}", D.mxn(p.facturacion.iloc[0]),
         f"cobrando {tarifa} USD por hora"),
        ("Margen de lo asignado", D.pct(R["margen"]), f"deja {D.mxn(R['utilidad'])} al mes"),
    ])

    # --- G01 nómina por estado ---
    t_est = R["por_estado"].copy()
    t_est = t_est.assign(costo=ui.dinero(t_est.costo),
                         parte=ui.porcentaje(R["por_estado"].costo / R["por_estado"].costo.sum(), 1))
    g01 = ui.tarjeta(
        "En qué se va la nómina cada mes",
        "Cuánto cuesta cada grupo de personas. Entre paréntesis, cuántas son.",
        ui.grafica(G.nomina_por_estado(R["por_estado"]), "f01"),
        ui.ver_datos(t_est, derecha=("personas", "costo", "parte"),
                     encabezados={"estado_banca": "Estado", "personas": "Personas",
                                  "costo": "Costo mensual", "parte": "Parte de la nómina"},
                     fuente=FUENTE_C),
        clase="c7", id_grafica="G01_nomina_por_estado", pregunta="Preguntas 4 y 6")

    # --- G02 banca por factor ---
    t_fb = fb.assign(factor=fb.factor.map(lambda f: f"×{f:.2f}"), costo_banca=ui.dinero(fb.costo_banca),
                     elegido=fb.elegido.map({True: "Sí", False: ""}))
    sube = fb.costo_banca.iloc[1] - fb.costo_banca.iloc[0]
    g02 = ui.tarjeta(
        "Cuánto cuesta la banca según la carga administrativa",
        f"Lo que cuestan al mes las {R['banca_personas']} personas sin proyecto, con cada factor.",
        ui.grafica(G.factor_banca(fb), "f02"),
        ui.ver_datos(t_fb, derecha=("costo_banca",),
                     encabezados={"factor": "Factor", "costo_banca": "Costo de la banca",
                                  "elegido": "Elegido"}, fuente="dim_colaborador"),
        nota=f"Con el ×1.25 que confirmó OT, la banca cuesta {D.mxn(sube)} más al mes que con el "
             "×1.20 que usábamos antes.",
        clase="c5", id_grafica="G02_banca_por_factor")

    # --- G03 margen por proyecto ---
    t_pro = gproy.assign(costo_mes=ui.dinero(gproy.costo_mes),
                         margen_40=ui.porcentaje(gproy.margen_40),
                         margen_45=ui.porcentaje(gproy.margen_45),
                         margen_50=ui.porcentaje(gproy.margen_50))[
        ["codigo_proyecto", "proyecto", "cliente", "personas", "costo_mes",
         "margen_40", "margen_45", "margen_50", "personas_bajo_20_a_45"]]
    g03 = ui.tarjeta(
        "Qué margen deja cada proyecto",
        "Un punto por cada tarifa posible. La franja gris es la meta de OT, de 20 a 30%.",
        ui.grafica(G.margen_por_proyecto(gproy), "f03"),
        ui.ver_datos(t_pro, derecha=("personas", "costo_mes", "margen_40", "margen_45", "margen_50",
                                     "personas_bajo_20_a_45"),
                     encabezados={"codigo_proyecto": "Código", "proyecto": "Proyecto", "cliente": "Cliente",
                                  "personas": "Personas", "costo_mes": "Costo al mes",
                                  "margen_40": "40 USD/h", "margen_45": "45 USD/h", "margen_50": "50 USD/h",
                                  "personas_bajo_20_a_45": "Personas bajo 20% a 45 USD/h"},
                     fuente=FUENTE_V),
        nota="Solo aparecen los 4 proyectos con gente asignada al corte; los otros 8 del catálogo "
             "no tienen asignaciones activas. Los márgenes se ven altos porque la tarifa es un "
             "supuesto: la app de OT todavía no la guarda.",
        clase="c12", id_grafica="G03_margen_por_proyecto", pregunta="Pregunta 8")

    def card_utilidad(g, col, titulo, explicacion, clase, id_g):
        t = g.assign(costo_mes=ui.dinero(g.costo_mes), ingreso=ui.dinero(g.ingreso),
                     utilidad_mes=ui.dinero(g.utilidad_mes), margen=ui.porcentaje(g.margen))
        return ui.tarjeta(
            titulo, explicacion,
            ui.grafica(G.utilidad_por(g, col), f"f_{col}"),
            ui.ver_datos(t, derecha=("personas", "costo_mes", "ingreso", "utilidad_mes", "margen"),
                         encabezados={col: titulo.split()[-1].capitalize(), "personas": "Personas",
                                      "costo_mes": "Costo al mes", "ingreso": "Ingreso",
                                      "utilidad_mes": "Utilidad al mes", "margen": "Margen"},
                         fuente=FUENTE_V),
            clase=clase, id_grafica=id_g, pregunta="Pregunta 9")

    g04 = card_utilidad(gcli, "cliente", "Qué cliente deja más dinero",
                        f"Utilidad al mes, cobrando {tarifa} USD por hora.", "c6",
                        "G04_utilidad_por_cliente")
    g05 = card_utilidad(gtipo, "tipo_proyecto", "Qué tipo de proyecto deja más dinero",
                        f"Utilidad al mes, cobrando {tarifa} USD por hora.", "c6",
                        "G05_utilidad_por_tipo")

    # --- G06 pronóstico ---
    t_p = p.assign(facturacion=ui.dinero(p.facturacion), costo_equipo=ui.dinero(p.costo_equipo),
                   utilidad=ui.dinero(p.utilidad))[["etiqueta", "asignaciones", "facturacion",
                                                    "costo_equipo", "utilidad"]]
    g06 = ui.tarjeta(
        "Lo que se espera facturar en los próximos seis meses",
        f"Contra lo que cuesta el equipo que está en proyectos, cobrando {tarifa} USD por hora.",
        ui.grafica(G.pronostico(p), "f06"),
        ui.ver_datos(t_p, derecha=("asignaciones", "facturacion", "costo_equipo", "utilidad"),
                     encabezados={"etiqueta": "Mes", "asignaciones": "Asignaciones",
                                  "facturacion": "Facturación", "costo_equipo": "Costo del equipo",
                                  "utilidad": "Utilidad"},
                     fuente="v_asignacion (fechas de inicio y fin de dim_fecha)"),
        nota="Las asignaciones sin fecha de fin se dan por indefinidas; por eso las barras casi no "
             "bajan. Con fechas reales, la caída podría ser mayor.",
        clase="c7", id_grafica="G06_facturacion_esperada", pregunta="Pregunta 11")

    # --- G07 top 10 ---
    t_top = t10.assign(costo_hora=ui.dinero(t10.costo_hora), utilidad_mes=ui.dinero(t10.utilidad_mes),
                       margen=ui.porcentaje(t10.margen))[
        ["id_colaborador", "proyecto", "costo_hora", "utilidad_mes", "margen"]]
    g07 = ui.tarjeta(
        "Los 10 consultores que más utilidad dejan",
        f"Cobrando {tarifa} USD por hora. Cada persona aparece con su ID de la app.",
        html.Div(ui.tabla(t_top, derecha=("costo_hora", "utilidad_mes", "margen"), id_col="id_colaborador",
                          encabezados={"id_colaborador": "ID", "proyecto": "Proyecto",
                                       "costo_hora": "Costo/h", "utilidad_mes": "Utilidad al mes",
                                       "margen": "Margen"}), className="envoltura-tabla completa"),
        nota="Como el escenario usa la misma tarifa para todos, el orden acaba siguiendo el costo "
             "por hora de cada quien. Para un orden real hace falta la tarifa que se cobra por perfil.",
        clase="c5", id_grafica="G07_top10_utilidad", pregunta="Pregunta 10")

    return hallazgos, kpis, [g01, g02, g03, g04, g05, g06, g07]
