"""Piezas de interfaz que se repiten en las cinco vistas.

Todo se arma con html puro de Dash para que el CSS de assets/estilo.css mande sobre el diseño.
"""
import pandas as pd
from dash import dcc, html

import graficas as G

GRAF = dict(config=G.CONFIG, style={"width": "100%"})


def kpis(items):
    """items: lista de (etiqueta, valor, pie)."""
    return html.Div([
        html.Div([html.Div(e, className="etiqueta"),
                  html.Div(v, className="valor"),
                  html.Div(p, className="pie")], className="kpi")
        for e, v, p in items], className="kpis")


def _celda(v, derecha):
    return html.Td(v, className="n" if derecha else "")


def tabla(df, derecha=(), id_col=None, encabezados=None):
    """Tabla con encabezados en mayúsculas, como las de la app de OT.

    df: DataFrame ya formateado para mostrar. derecha: columnas alineadas a la derecha
    (números). id_col: columna que va en negritas. encabezados: {columna: texto}.
    """
    enc = encabezados or {}
    cols = list(df.columns)
    return html.Table([
        html.Thead(html.Tr([html.Th(enc.get(c, c), className="n" if c in derecha else "") for c in cols])),
        html.Tbody([
            html.Tr([
                html.Td(fila[c], className="id" if c == id_col else ("n" if c in derecha else ""))
                for c in cols
            ]) for _, fila in df.iterrows()
        ])
    ], className="tbl")


def ver_datos(df, derecha=(), id_col=None, encabezados=None, fuente=None):
    """El botón «Ver datos» de cada gráfica. Es un <details> nativo: no necesita callback."""
    return html.Details([
        html.Summary("Ver datos"),
        html.Div(tabla(df, derecha, id_col, encabezados), className="envoltura-tabla"),
        html.Div(f"Fuente: {fuente}", className="fuente") if fuente else None,
    ], className="datos")


def tarjeta(titulo, explicacion, cuerpo=None, datos=None, nota=None, clase="c6", id_grafica=None,
            pregunta=None):
    """Una gráfica o tabla: título en palabras llanas, una línea que explica qué se está viendo,
    y el número de pregunta del reto como etiqueta discreta a la derecha."""
    cabeza = [html.Div([html.H3(titulo), html.Div(explicacion, className="pregunta")])]
    if pregunta:
        cabeza.append(html.Span(pregunta, className="etiqueta-pregunta"))
    interior = [html.Header(cabeza)]
    if cuerpo is not None:
        interior.append(cuerpo)
    if nota:
        interior.append(html.Div(nota, className="nota"))
    if datos is not None:
        interior.append(datos)
    return html.Div(interior, className=f"tarjeta {clase}", id=id_grafica) if id_grafica \
        else html.Div(interior, className=f"tarjeta {clase}")


def grafica(fig, id_):
    return dcc.Graph(figure=fig, id=id_, **GRAF)


def hallazgos(items):
    """Resumen de arriba: lo que la Dirección necesita saber antes de mirar una sola gráfica.
    items: lista de (titular, cifra, explicación)."""
    return html.Div([
        html.Div([
            html.Div(titular, className="h-titular"),
            html.Div(cifra, className="h-cifra"),
            html.Div(texto, className="h-texto"),
        ], className="hallazgo") for titular, cifra, texto in items
    ], className="hallazgos")


# El recorrido Dirección → Operación → Cotizador → Calidad es la «historia» del reto:
# cada vista cierra enlazando con la pregunta que abre la siguiente.
RECORRIDO = ["/direccion", "/operacion", "/cotizador", "/calidad"]


def siguiente(desde, frase, boton, destino):
    """Bloque de cierre de cada vista: la pregunta que sigue y el botón que lleva allá."""
    paso = RECORRIDO.index(desde) + 1
    return html.Div([
        html.Div([
            html.Div(f"Paso {paso} de {len(RECORRIDO)}", className="paso-num"),
            html.Div(frase, className="paso-frase"),
        ]),
        dcc.Link(boton, href=destino, className="boton"),
    ], className="siguiente", id="bloque-siguiente")


def encabezado(titulo, descripcion, pastilla="Corte 16 nov 2026"):
    return html.Div([
        html.Div([html.H1(titulo), html.P(descripcion)]),
        html.Span(pastilla, className="pastilla"),
    ], className="encabezado")


# Estilos para las tablas interactivas (dash_table), con el mismo aspecto que las de arriba.
TABLA_INTERACTIVA = dict(
    style_as_list_view=True,
    style_table={"overflowX": "auto"},
    style_header={
        "backgroundColor": "#fafbfc", "fontWeight": "600", "fontSize": "10.5px",
        "textTransform": "uppercase", "letterSpacing": "0.07em", "color": G.TENUE,
        "border": "none", "borderBottom": f"1px solid {G.BORDE}", "padding": "9px 11px",
        "fontFamily": G.SANS,
    },
    style_cell={
        "fontFamily": G.SANS, "fontSize": "13px", "color": G.TINTA, "padding": "9px 11px",
        "border": "none", "borderBottom": f"1px solid {G.REJILLA}", "textAlign": "left",
        "whiteSpace": "normal", "height": "auto", "backgroundColor": G.SUPERFICIE,
    },
    style_data_conditional=[{"if": {"state": "selected"},
                             "backgroundColor": "#eff6ff", "border": "none"}],
)


def dinero(s):
    return s.map(lambda v: "—" if pd.isna(v) else f"${v:,.0f}")


def porcentaje(s, dec=0):
    return s.map(lambda v: "—" if pd.isna(v) else f"{v * 100:.{dec}f}%")


def entero(s):
    return s.map(lambda v: "—" if pd.isna(v) else f"{int(v):,}")
