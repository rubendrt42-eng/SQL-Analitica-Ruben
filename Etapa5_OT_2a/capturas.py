"""Saca las capturas del tablero para el documento de la entrega.

Levanta la app, recorre las cinco vistas y guarda en capturas/:
  T1…T5   cada vista completa
  G01…G22 cada gráfica o tabla por separado
  H1…H7   los siete pasos de la historia, y H8 las conclusiones

    python capturas.py                      # levanta la app solo mientras saca las capturas
    python capturas.py --url http://127.0.0.1:8050   # usa una que ya esté corriendo

Las imágenes salen al doble de resolución (deviceScaleFactor 2) para que se vean bien impresas.
"""
import argparse
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

AQUI = Path(__file__).resolve().parent
DESTINO = AQUI / "capturas"
ANCHO, ALTO = 1440, 1000
ESCALA = 2
# Algunos contenedores traen el navegador en una ruta fija; si el de Playwright no está, se usa esa.
CHROMIUM_ALTERNO = "/opt/pw-browsers/chromium"

VISTAS = [("T1_historia", "/historia"), ("T2_direccion", "/direccion"), ("T3_operacion", "/operacion"),
          ("T4_cotizador", "/cotizador"), ("T5_calidad", "/calidad")]

# Cada elemento con el id que lleva en la página. El orden es el del documento.
ELEMENTOS = {
    "/direccion": ["G01_nomina_por_estado", "G02_banca_por_factor", "G03_margen_por_proyecto",
                   "G04_utilidad_por_cliente", "G05_utilidad_por_tipo", "G06_facturacion_esperada",
                   "G07_top10_utilidad"],
    "/operacion": ["G08_liberaciones", "G09_quien_se_libera", "G10_buscador_talento",
                   "G11_habilidad_una_persona", "G12_habilidades_por_estado", "G13_costo_por_hora",
                   "G14_banca_por_tecnologia", "G15_simulador_dedicacion"],
    "/cotizador": ["G16_cotizador_entradas", "G17_cotizador_cascada"],
    "/calidad": ["G18_semaforo", "G19_campos_faltantes", "G20_campos_obligatorios",
                 "G21_datos_nuevos", "G22_kpis"],
}


def puerto_libre(puerto):
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", puerto)) != 0


def esperar(url, segundos=60):
    import urllib.error
    import urllib.request
    for _ in range(segundos * 2):
        try:
            urllib.request.urlopen(url, timeout=2)
            return True
        except urllib.error.HTTPError:
            return True
        except Exception:
            time.sleep(0.5)
    return False


def navegador(p):
    try:
        return p.chromium.launch(args=["--no-sandbox"])
    except Exception:
        return p.chromium.launch(executable_path=CHROMIUM_ALTERNO, args=["--no-sandbox"])


def asentar(pagina, espera=2200):
    """Espera a que Dash termine sus callbacks y a que Plotly dibuje."""
    pagina.wait_for_load_state("networkidle")
    pagina.wait_for_timeout(espera)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", help="app ya levantada; si no se da, este script la levanta")
    ap.add_argument("--puerto", type=int, default=8057)
    args = ap.parse_args()

    DESTINO.mkdir(exist_ok=True)
    proceso = None
    url = args.url
    if not url:
        if not puerto_libre(args.puerto):
            sys.exit(f"El puerto {args.puerto} está ocupado. Usa --puerto o --url.")
        entorno = {**os.environ, "PUERTO_CAPTURAS": str(args.puerto)}
        proceso = subprocess.Popen([sys.executable, "-c",
                                    f"import app; app.app.run(host='127.0.0.1', port={args.puerto})"],
                                   cwd=AQUI, env=entorno,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        url = f"http://127.0.0.1:{args.puerto}"
        print(f"Levantando la app en {url} …")
        if not esperar(url):
            proceso.terminate()
            sys.exit("La app no respondió.")

    hechas, problemas = [], []
    try:
        with sync_playwright() as p:
            navi = navegador(p)
            ctx = navi.new_context(viewport={"width": ANCHO, "height": ALTO},
                                   device_scale_factor=ESCALA)
            pagina = ctx.new_page()
            errores = []
            pagina.on("pageerror", lambda e: errores.append(str(e)[:160]))

            # ---------- vistas completas y elementos ----------
            for nombre, ruta in VISTAS:
                pagina.goto(url + ruta)
                asentar(pagina)
                archivo = DESTINO / f"{nombre}.png"
                pagina.screenshot(path=archivo, full_page=True)
                hechas.append(archivo)
                for id_ in ELEMENTOS.get(ruta, []):
                    caja = pagina.locator(f"#{id_}")
                    if caja.count() == 0:
                        problemas.append(f"{id_}: no está en {ruta}")
                        continue
                    caja.scroll_into_view_if_needed()
                    pagina.wait_for_timeout(350)
                    archivo = DESTINO / f"{id_}.png"
                    caja.screenshot(path=archivo)
                    hechas.append(archivo)

            # ---------- los siete pasos de la historia ----------
            pagina.goto(url + "/historia")
            asentar(pagina)
            for paso in range(1, 8):
                if paso > 1:
                    pagina.locator("button#paso-siguiente").click()
                    pagina.wait_for_timeout(1400)
                caja = pagina.locator(f"#H{paso}")
                caja.wait_for(state="visible", timeout=10000)
                archivo = DESTINO / f"H{paso}.png"
                caja.screenshot(path=archivo)
                hechas.append(archivo)
            conclusiones = pagina.locator("#H8_conclusiones")
            conclusiones.wait_for(state="visible", timeout=10000)
            archivo = DESTINO / "H8_conclusiones.png"
            conclusiones.screenshot(path=archivo)
            hechas.append(archivo)

            if errores:
                problemas.append("errores de la página: " + " | ".join(dict.fromkeys(errores)))
            navi.close()
    finally:
        if proceso:
            proceso.terminate()
            proceso.wait(timeout=10)

    print(f"\n{len(hechas)} capturas en {DESTINO}")
    chicas = [f.name for f in hechas if f.stat().st_size < 6000]
    if chicas:
        problemas.append("se ven vacías: " + ", ".join(chicas))
    for p_ in problemas:
        print("  AVISO:", p_)
    if not problemas:
        print("  Sin avisos.")


if __name__ == "__main__":
    main()
