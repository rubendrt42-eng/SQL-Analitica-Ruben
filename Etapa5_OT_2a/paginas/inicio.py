"""La raíz del sitio lleva a Dirección, que es la portada del tablero."""
import dash
from dash import dcc

dash.register_page(__name__, path="/", name="Inicio", order=0)

layout = dcc.Location(pathname="/direccion", id="ir-a-direccion")
