"""Banca y proyectos de OT Consulting · Etapa 5 (2a parte) · Equipo 1, TI2006B Gpo 301.

Tablero en Plotly Dash conectado al modelo estrella que vive en la base de datos del servidor.
Cada vista tiene su propia dirección: /direccion, /operacion, /cotizador, /calidad.
Los supuestos (factor administrativo, tarifa de venta y tipo de cambio) viven en la barra lateral
y recalculan todas las vistas.

    python app.py                 # local, http://127.0.0.1:8050
    gunicorn app:server           # servidor

La base sale de la variable de entorno DB_URL; si no existe, usa bd/ot_estrella.db.
"""
import dash
from dash import Input, Output, dcc, html

import datos as D

app = dash.Dash(
    __name__,
    use_pages=True,
    pages_folder="paginas",
    title="Banca y proyectos · OT Consulting",
    update_title=None,
    suppress_callback_exceptions=True,
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}],
)
server = app.server          # lo que levantan Vercel y gunicorn

# Cada vista lleva una línea que dice para qué sirve: quien abre esto es la Dirección de OT,
# no alguien que ya conoce el tablero.
VISTAS = [
    ("/direccion", "Dirección", "En qué se va el dinero"),
    ("/operacion", "Operación", "Quién está libre y cuándo"),
    ("/cotizador", "Cotizador", "Precio de un equipo nuevo"),
    ("/calidad", "Calidad de los datos", "Qué falta capturar"),
]


def barra_lateral():
    return html.Aside(html.Div([
        html.Div([
            html.B([html.Span("OT"), html.I("CONSULTING")]),
            html.Span("Analítica de banca y proyectos"),
        ], className="logo"),

        html.Nav([
            dcc.Link([html.Span(nombre, className="nav-nombre"),
                      html.Span(pie, className="nav-pie")],
                     href=ruta, id={"tipo": "nav", "ruta": ruta})
            for ruta, nombre, pie in VISTAS], className="vistas", id="nav"),

        html.Div([
            html.H4("SUPUESTOS"),
            html.Label("Factor de costo administrativo"),
            dcc.Dropdown(id="factor", clearable=False, value=D.FACTOR,
                         options=[{"label": f"×{f:.2f}", "value": f} for f in D.FACTORES]),
            html.Label("Tarifa de venta (USD por hora)"),
            dcc.Dropdown(id="tarifa", clearable=False, value=45,
                         options=[{"label": f"{t} USD/h", "value": t} for t in D.ESCENARIOS]),
            html.Label("Tipo de cambio (MXN por USD)"),
            dcc.Dropdown(id="tc", clearable=False, value=D.TC,
                         options=[{"label": f"{v:.2f} MXN", "value": v} for v in (17.50, 18.00, 18.55, 19.00, 19.50)]),
        ], className="supuestos"),

        html.Div([
            html.Div([html.B("Datos al "), "16 de noviembre de 2026"]),
            html.Div("Cada persona aparece con su ID, no con su nombre."),
            html.Div(D.origen(), className="tenue"),
            html.Div("Equipo 1 · TI2006B Gpo 301", className="tenue"),
        ], className="pie-lateral"),
    ], className="fijo"))


app.layout = html.Div([
    dcc.Location(id="url"),
    dcc.Store(id="supuestos", storage_type="session"),
    dcc.Store(id="equipo-cotizador", storage_type="session", data=[]),
    html.Div([barra_lateral(), html.Main(dash.page_container)], className="capa"),
])


@app.callback(Output("supuestos", "data"),
              Input("factor", "value"), Input("tarifa", "value"), Input("tc", "value"))
def guardar_supuestos(factor, tarifa, tc):
    """Un solo lugar con los supuestos; todas las vistas leen de aquí."""
    return {"factor": factor or D.FACTOR, "tarifa": tarifa or 45, "tc": tc or D.TC}


@app.callback(Output({"tipo": "nav", "ruta": dash.ALL}, "className"), Input("url", "pathname"))
def marcar_vista(ruta):
    rutas = [v[0] for v in VISTAS]
    actual = ruta if ruta in rutas else "/direccion"
    return ["activo" if r == actual else "" for r in rutas]


if __name__ == "__main__":
    app.run(debug=False, host="127.0.0.1", port=8050)
