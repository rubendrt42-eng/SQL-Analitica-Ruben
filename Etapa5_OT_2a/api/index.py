"""Punto de entrada para Vercel: expone el servidor Flask que trae Dash adentro.

Vercel busca una variable llamada `app` que sea una aplicación WSGI. La nuestra es
`server` dentro de app.py, así que aquí solo se renombra.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import server as app        # noqa: E402  (la ruta tiene que armarse antes del import)
