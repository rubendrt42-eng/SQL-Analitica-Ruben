"""Calidad y captura: los tres puntos que nos pidió el socio formador.

1. Qué campos deberían ser obligatorios y en qué pantalla de su app.
2. Qué datos no existen hoy, para qué sirven y dónde capturarlos.
3. Qué indicadores se pueden calcular y qué tan confiables son con los datos de hoy.
"""
import pandas as pd
import dash
from dash import Input, Output, callback, html

import datos as D
import graficas as G
import ui

dash.register_page(__name__, path="/calidad", name="Calidad y captura", order=4)


def _tabla_fija(filas, columnas, id_tarjeta, titulo, ayuda):
    df = pd.DataFrame(filas, columns=columnas)
    return html.Div([
        html.Div(titulo, className="subtitulo"),
        html.Div(ayuda, className="ayuda"),
        html.Div(ui.tabla(df), className="envoltura-tabla completa"),
    ], id=id_tarjeta, style={"marginTop": "4px"})


def layout(**_):
    return html.Div([
        ui.encabezado("Calidad y captura",
                      "Qué tan confiables son los números de arriba, qué campos conviene volver obligatorios "
                      "en la app de OT y qué falta capturar."),
        html.Div(id="cal-kpis"),
        html.Div(id="cal-graficas", className="rejilla"),
        html.Div(id="cal-tablas"),
        ui.siguiente("/calidad",
                     "Hasta aquí el recorrido: cuánto cuesta la banca, quién está disponible, "
                     "cuánto cobrar por un equipo y qué falta capturar.",
                     "Volver al inicio", "/direccion"),
    ])


@callback(Output("cal-kpis", "children"), Output("cal-graficas", "children"),
          Output("cal-tablas", "children"), Input("supuestos", "data"))
def pintar(s):
    s = s or {}
    factor, tarifa, tc = s.get("factor", D.FACTOR), s.get("tarifa", 45), s.get("tc", D.TC)
    c = D.colaboradores(factor)
    a = D.asignaciones(factor, tc)
    ap = D.con_proyecto(a)
    R = D.resumen(factor, tc, tarifa)
    h = D.leer("habilidades")
    fig_sem, sem = G.semaforo(a)
    faltan = D.campos_faltantes(a)
    n = dict(zip(faltan.campo, faltan.registros))
    sin_tipo = int((c.tipo_colaborador == "Sin definir").sum())

    kpis = ui.kpis(
        [(f"Registros en {x.lower()}", str(int(sem[x])), f"{sem[x] / sem.sum():.0%} del total")
         for x in ["Verde", "Amarillo", "Rojo"]] +
        [("Colaboradores sin tipo", str(sin_tipo), "por eso quedan como «por confirmar»")])

    t_sem = sem.rename_axis("semaforo").reset_index(name="registros")
    t_sem["parte"] = ui.porcentaje(t_sem.registros / t_sem.registros.sum(), 1)
    g18 = ui.tarjeta(
        "¿Qué tan completos están los registros?",
        "Pregunta 12 · Verde desde 80% de los campos clave, Amarillo de 50 a 79%, Rojo menos de 50%",
        ui.grafica(fig_sem, "f18"),
        ui.ver_datos(t_sem, derecha=("registros", "parte"),
                     encabezados={"semaforo": "Semáforo", "registros": "Registros", "parte": "Parte"},
                     fuente="v_asignacion (dim_calidad)"),
        clase="c6", id_grafica="G18_semaforo")

    g19 = ui.tarjeta(
        "Campos que más faltan", "Pregunta 12 · a cuántos registros les falta cada campo",
        ui.grafica(G.campos(faltan), "f19"),
        ui.ver_datos(faltan, derecha=("registros",),
                     encabezados={"campo": "Campo", "registros": "Registros sin dato"},
                     fuente="dim_calidad (campos_por_revisar)"),
        clase="c6", id_grafica="G19_campos_faltantes")

    # ---------- 1. campos obligatorios ----------
    t20 = _tabla_fija(
        [["Rol en el proyecto", n.get("rol", 0), "Asignaciones",
          "Obligatorio y con lista del catálogo de roles, no texto libre", "Margen por rol, buscador"],
         ["Puesto", n.get("puesto", 0), "Colaboradores",
          "Obligatorio al dar de alta, con lista de puestos", "Costo por hora, cotizador"],
         ["Tipo de colaborador", sin_tipo, "Colaboradores",
          "Obligatorio: consultor, gerente, administrativo, etc.",
          f"Banca real (hoy hay {R['por_confirmar_personas']} por confirmar)"],
         ["Habilidades", n.get("habilidades", 0), "Matriz de habilidades",
          "Al dar de alta, mínimo su tecnología principal y nivel; revisión cada 6 meses",
          "Buscador, habilidades críticas"],
         ["Fecha de inicio", n.get("fecha de inicio", 0), "Asignaciones", "Obligatoria",
          "Pronóstico de facturación"],
         ["Fecha de fin", n.get("fecha de fin", 0), "Asignaciones",
          "Obligatoria, o una casilla de «indefinida» para que no se confunda con un olvido",
          "Liberaciones a 30, 60 y 90 días"],
         ["Sueldo total integrado", n.get("costo", 0), "Colaboradores (solo administradores)",
          "Obligatorio para los facturables", "Costo de la banca, margen"]],
        ["Campo", "Registros sin dato", "Pantalla de la app", "Propuesta", "Indicador que mejora"],
        "G20_campos_obligatorios", "1. Campos que deberían ser obligatorios",
        "Lo que hoy se puede dejar vacío en las pantallas de captura y le quita confianza a los indicadores.")

    # ---------- 2. datos nuevos ----------
    t21 = _tabla_fija(
        [["Horas o % de dedicación por asignación", "Utilización real y horas pagadas que no se facturan",
          "Asignaciones (campo nuevo)", "Gerente de proyecto", "Al asignar y cuando cambie"],
         ["Horas trabajadas por semana", "Comparar lo planeado contra lo real",
          "Pantalla nueva: registro de horas (o cargar las bitácoras que ya piden los clientes)",
          "Consultor", "Semanal"],
         ["Tarifa de venta por hora", "Margen real en lugar de escenarios de 40, 45 y 50 USD",
          "Traerla del CRM de OT, donde ya existe, o en Proyectos (campo nuevo)",
          "Dirección", "Al ganar el proyecto"],
         ["% de riesgo y descuento negociado", "Cuánto margen se va en la negociación",
          "Proyectos (campos nuevos)", "Dirección", "Al cerrar la venta"],
         ["Tarifa estándar por tipo de consultor", "Cotizar con el método de OT",
          "Roles (pantalla existente, campo nuevo)", "Dirección", "En cada revisión de precios"],
         ["Factor de costo administrativo", f"Que todos los cálculos usen el mismo factor (hoy {factor:.2f})",
          "Pantalla nueva: Configuración", "Finanzas", "Cada 6 meses"],
         ["Oportunidades por ganar, con monto y fecha",
          "Pronóstico de facturación y de quién saldrá de la banca",
          "Traerlas del pipeline del CRM de OT, o en Proyectos con estatus «Por iniciar»",
          "Comercial", "Semanal"]],
        ["Dato", "Para qué sirve", "Dónde capturarlo", "Quién lo captura", "Cada cuándo"],
        "G21_datos_nuevos", "2. Datos que hoy no existen y hacen falta",
        "Sin estos datos hay indicadores que solo se pueden estimar con supuestos.")

    # ---------- 3. KPIs y su confianza ----------
    g = D.margen_por_proyecto(ap)
    conteo, _ = D.liberaciones(a)
    p = D.pronostico(a, tarifa)
    t22 = _tabla_fija(
        [["% de la nómina asignada a proyectos", "costo de los asignados ÷ nómina total",
          D.pct(R["pct_asignado"], 1), "Sí"],
         ["Costo mensual de la banca", f"sueldo integrado × {factor:.2f} de los facturables sin proyecto",
          D.mxn(R["banca"]), "Sí"],
         ["Personas por confirmar", "colaboradores sin tipo y sin proyecto",
          str(R["por_confirmar_personas"]), "Parcial: falta el tipo"],
         ["Margen por proyecto", "(ingreso − costo) ÷ costo",
          f"{D.pct(g.margen_45.min())} a {D.pct(g.margen_45.max())} a {tarifa} USD/h",
          "Parcial: la tarifa es un escenario"],
         ["Facturación esperada a 6 meses", "tarifa × tipo de cambio × horas de las asignaciones activas",
          D.mxn(p.facturacion.sum()), "Parcial: faltan fechas y la tarifa real"],
         ["Liberaciones a 30, 60 y 90 días", "asignaciones cuya fecha de fin cae en la ventana",
          str(int(conteo.iloc[:3].asignaciones.sum())), "Parcial: casi ninguna tiene fecha de fin"],
         ["Habilidades que dependen de una persona",
          "habilidades con un solo colaborador avanzado o experto",
          str(D.dependen_de_una(h).nombre_completo.nunique()), "Sí"],
         ["% de registros en verde", "registros con 80% o más de campos clave ÷ total",
          D.pct(sem["Verde"] / sem.sum(), 1), "Sí"],
         ["Utilización real", "horas facturadas ÷ horas disponibles", "No se puede calcular",
          "No: faltan horas por asignación"],
         ["Margen real después de negociar", "(precio cobrado − costo) ÷ costo", "No se puede calcular",
          "No: falta la tarifa y el descuento"]],
        ["Indicador", "Cómo se calcula", "Valor hoy", "¿Confiable hoy?"],
        "G22_kpis", "3. Indicadores y qué tan confiables son hoy",
        "Los que salen de datos capturados son confiables; los de dinero todavía dependen de escenarios.")

    return kpis, [g18, g19], [t20, t21, t22]
