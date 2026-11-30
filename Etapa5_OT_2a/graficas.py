"""Gráficas del tablero (Plotly) y los colores de toda la app, en un solo lugar.

La paleta de interfaz sale de la app de OT (ot-apps-demo.web.app): rojo #cc0000, barra negra #111111
y neutrales tipo slate. El rojo de OT es solo de navegación: nunca entra a una gráfica, porque contra
el naranja de «En banca» queda a ΔE 10.4, debajo del piso de 15 incluso con visión normal, y se
confundirían. Los colores de datos se validaron aparte (banda de luminosidad, piso de croma,
separación para daltonismo y contraste contra el blanco).
"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go

from datos import ESCENARIOS, ESTADOS, META, VENTANAS, mxn, pct

# ---------- interfaz (tokens de OT) ----------
ROJO_OT = "#cc0000"
NEGRO_OT = "#111111"
PAGINA = "#f3f4f6"
SUPERFICIE = "#ffffff"
BORDE = "#e5e7eb"
TINTA, TINTA2, TENUE = "#111827", "#475569", "#64748b"
REJILLA = "#eef2f6"
LINEA = "#e2e8f0"
SANS = "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"

# ---------- datos ----------
# categóricos: el estado de la persona tiene siempre el mismo color en todas las gráficas
COLOR_ESTADO = {"Asignado": "#2a78d6", "En banca": "#e0531f", "Por confirmar": "#1a9e6e",
                "No facturable": "#9aa4ab"}       # gris: queda fuera del análisis, por eso no tiene color
# secuencial: los tres escenarios de tarifa en un solo tono, de claro a oscuro
COLOR_TARIFA = {40: "#9dc2f0", 45: "#2a78d6", 50: "#123f72"}
# estado del dato: verde y rojo son los mismos que usa la app de OT en sus pastillas
SEMAFORO = {"Verde": "#16a34a", "Amarillo": "#d97706", "Rojo": "#dc2626"}
BANCA_CLARO = "#f0cdbd"                            # naranja atenuado, para los factores no elegidos
META_FRANJA = "#e8efe9"

CONFIG = {"displayModeBar": False, "responsive": True}
ETIQ_VENTANA = {"0 a 30 días": "0–30<br>días", "31 a 60 días": "31–60<br>días", "61 a 90 días": "61–90<br>días",
                "Más de 90 días": "Más de<br>90 días", "Sin fecha de fin": "Sin fecha<br>de fin"}
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def _base(fig, alto=300, leyenda=False, eje_valor="x"):
    """Rejilla tenue, ejes sin adornos, tipografía del sistema. Nunca dos ejes de valor."""
    fig.update_layout(
        height=alto, margin=dict(l=4, r=26, t=34 if leyenda else 8, b=4),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", showlegend=leyenda,
        font=dict(family=SANS, size=12.5, color=TINTA2),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0, xanchor="left", title=None,
                    font=dict(size=12, color=TINTA2), bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor=SUPERFICIE, bordercolor=BORDE,
                        font=dict(family=SANS, color=TINTA, size=12)),
        bargap=0.5, separators=".,")
    rejilla = dict(showgrid=True, gridcolor=REJILLA, gridwidth=1, zeroline=False, showline=False, ticks="",
                   tickfont=dict(color=TENUE, size=12))
    categoria = dict(showgrid=False, zeroline=False, showline=True, linecolor=LINEA, ticks="",
                     tickfont=dict(color=TINTA2, size=12.5))
    if eje_valor == "x":
        fig.update_xaxes(**rejilla)
        fig.update_yaxes(**categoria)
    else:
        fig.update_yaxes(**rejilla)
        fig.update_xaxes(**categoria)
    return fig


def _barras(**kw):
    """Barra delgada, punta redondeada y 2px de separación en blanco (no un borde de color)."""
    kw.setdefault("marker", {})
    kw["marker"].setdefault("cornerradius", 4)
    kw["marker"].setdefault("line", dict(color=SUPERFICIE, width=2))
    kw.setdefault("constraintext", "none")
    return go.Bar(**kw)


def vacia(mensaje="Sin datos con estos filtros"):
    fig = go.Figure()
    fig.add_annotation(text=mensaje, showarrow=False, font=dict(size=13, color=TENUE),
                       xref="paper", yref="paper", x=0.5, y=0.5)
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return _base(fig, 180)


# ---------------- Dirección ----------------

def nomina_por_estado(por_estado):
    d = por_estado.iloc[::-1]
    total = por_estado.costo.sum()
    fig = go.Figure(_barras(
        y=[f"{e} ({int(n)})" for e, n in zip(d.estado_banca, d.personas)], x=d.costo, orientation="h",
        marker=dict(color=[COLOR_ESTADO[e] for e in d.estado_banca]),
        text=[f"{mxn(v)}  ·  {v / total:.0%}" for v in d.costo],
        textposition="outside", cliponaxis=False, textfont=dict(color=TINTA, size=12.5),
        hovertemplate="%{y}<br>%{x:$,.0f} al mes<extra></extra>"))
    fig.update_xaxes(tickprefix="$", tickformat="~s", range=[0, d.costo.max() * 1.95])
    return _base(fig, 232)


def factor_banca(costos):
    """costos: DataFrame factor, costo_banca, elegido(bool)."""
    fig = go.Figure(_barras(
        x=[f"×{f:.2f}" for f in costos.factor], y=costos.costo_banca,
        marker=dict(color=[COLOR_ESTADO["En banca"] if e else BANCA_CLARO for e in costos.elegido]),
        text=[mxn(v) for v in costos.costo_banca], textposition="outside", cliponaxis=False,
        textfont=dict(color=TINTA, size=12.5),
        hovertemplate="Factor %{x}<br>Banca %{y:$,.0f} al mes<extra></extra>"))
    fig.update_yaxes(tickprefix="$", tickformat="~s", range=[0, costos.costo_banca.max() * 1.3])
    return _base(fig, 232, eje_valor="y")


def margen_por_proyecto(g):
    if g.empty:
        return vacia("Ningún proyecto tiene personas con sueldo capturado")
    etiquetas = [f"{p} · {c}" for p, c in zip(g.proyecto, g.cliente)]
    fig = go.Figure()
    fig.add_vrect(x0=META[0], x1=META[1], fillcolor=META_FRANJA, line_width=0, layer="below")
    for t in ESCENARIOS:
        fig.add_trace(go.Scatter(
            x=g[f"margen_{t}"], y=etiquetas, mode="markers", name=f"{t} USD/h",
            marker=dict(size=13, color=COLOR_TARIFA[t], line=dict(color=SUPERFICIE, width=2)),
            customdata=np.stack([g.personas, g.costo_mes], axis=1),
            hovertemplate=f"%{{y}}<br>A {t} USD/h: margen %{{x:.0%}}<br>"
                          "%{customdata[0]} personas · costo %{customdata[1]:$,.0f}/mes<extra></extra>"))
    fig.update_xaxes(tickformat=".0%", range=[0, max(g.margen_50.max() * 1.08, 0.5)])
    return _base(fig, 60 + 56 * len(g), leyenda=True)


def utilidad_por(g, columna):
    if g.empty:
        return vacia()
    fig = go.Figure(_barras(
        y=g[columna], x=g.utilidad_mes, orientation="h", marker=dict(color=COLOR_ESTADO["Asignado"]),
        text=[f"{mxn(u)}  ·  margen {pct(m)}" for u, m in zip(g.utilidad_mes, g.margen)],
        textposition="outside", cliponaxis=False, textfont=dict(color=TINTA, size=12.5),
        customdata=np.stack([g.personas, g.costo_mes], axis=1),
        hovertemplate="%{y}<br>Utilidad %{x:$,.0f} al mes<br>"
                      "%{customdata[0]} personas · costo %{customdata[1]:$,.0f}<extra></extra>"))
    fig.update_xaxes(tickprefix="$", tickformat="~s", range=[0, g.utilidad_mes.max() * 2.0])
    return _base(fig, 66 + 44 * len(g))


def pronostico(p):
    fig = go.Figure()
    fig.add_trace(_barras(x=p.etiqueta, y=p.facturacion, name="Facturación esperada",
                          marker=dict(color=COLOR_ESTADO["Asignado"]), customdata=p.asignaciones,
                          text=[mxn(v) for v in p.facturacion], textposition="outside", cliponaxis=False,
                          textfont=dict(size=11.5, color=TINTA), textangle=0,
                          hovertemplate="%{x}<br>Facturación %{y:$,.0f}<br>"
                                        "%{customdata} asignaciones activas<extra></extra>"))
    fig.add_trace(_barras(x=p.etiqueta, y=p.costo_equipo, name="Costo del equipo asignado",
                          marker=dict(color=COLOR_ESTADO["En banca"]),
                          hovertemplate="%{x}<br>Costo %{y:$,.0f}<extra></extra>"))
    fig.update_layout(barmode="group", bargroupgap=0.14, uniformtext=dict(minsize=10, mode="show"))
    fig.update_yaxes(tickprefix="$", tickformat="~s", range=[0, p.facturacion.max() * 1.22])
    return _base(fig, 290, leyenda=True, eje_valor="y")


# ---------------- Operación ----------------

def liberaciones(conteo):
    fig = go.Figure(_barras(
        x=[ETIQ_VENTANA.get(v, v) for v in conteo.ventana], y=conteo.asignaciones,
        marker=dict(color=[COLOR_ESTADO["Asignado"] if v.endswith("días") else "#c3cdd6"
                           for v in conteo.ventana]),
        text=conteo.asignaciones, textposition="outside", cliponaxis=False,
        textfont=dict(color=TINTA, size=12.5),
        hovertemplate="%{x}<br>%{y} asignaciones<extra></extra>"))
    fig.update_yaxes(range=[0, max(conteo.asignaciones.max() * 1.22, 2)], dtick=5)
    return _base(fig, 260, eje_valor="y")


def linea_de_tiempo(con_fecha, corte):
    if con_fecha.empty:
        return vacia("Ninguna asignación tiene fecha de fin")
    d = con_fecha.copy()
    d["fecha_fin"] = pd.to_datetime(d.fecha_fin)
    d["etiqueta"] = d.id_colaborador + " · " + d.proyecto
    corte = pd.Timestamp(corte)
    fig = go.Figure()
    fig.add_vrect(x0=corte, x1=corte + pd.Timedelta(days=90), fillcolor=META_FRANJA, line_width=0,
                  layer="below", annotation_text="próximos 90 días", annotation_position="top left",
                  annotation_font=dict(size=11, color=TENUE))
    fig.add_trace(go.Scatter(
        x=d.fecha_fin, y=d.etiqueta, mode="markers+text", text=d.fecha_fin.dt.strftime("%d/%m/%Y"),
        textposition="middle right", textfont=dict(size=11, color=TINTA2),
        marker=dict(size=12, color=COLOR_ESTADO["Asignado"], line=dict(color=SUPERFICIE, width=2)),
        customdata=d.dias_para_liberarse,
        hovertemplate="%{y}<br>Termina %{x|%d %b %Y} (en %{customdata:.0f} días)<extra></extra>"))
    fin = d.fecha_fin.max() + pd.Timedelta(days=200)
    marcas = pd.date_range(corte.normalize().replace(day=1) + pd.offsets.MonthBegin(1), fin, freq="6MS")
    fig.update_xaxes(range=[corte - pd.Timedelta(days=20), fin], tickvals=marcas,
                     ticktext=[f"{MESES[m.month - 1]} {m.year}" for m in marcas])
    fig.update_yaxes(autorange="reversed")
    return _base(fig, 90 + 34 * len(d))


def costo_hora(c, tc):
    f = c[(c.es_facturable == 1) & c.costo_hora.notna()].copy()
    tipos = ["Consultor", "Consultor (inferido)", "Gerente de proyectos"]
    fig = go.Figure()
    for t in ESCENARIOS:
        fig.add_vline(x=t * tc, line=dict(color=COLOR_TARIFA[t], width=1.5, dash="dot"))
        fig.add_annotation(x=t * tc, y=1.0, yref="paper", yanchor="bottom", showarrow=False,
                           xanchor="left" if t == ESCENARIOS[-1] else "center",
                           text=f"{t} USD/h" if t == ESCENARIOS[-1] else f"{t}",
                           font=dict(size=11, color=TINTA2))
    rng = np.random.default_rng(7)
    for i, t in enumerate(tipos):
        d = f[f.tipo_colaborador == t]
        if d.empty:
            continue
        fig.add_trace(go.Scatter(
            x=d.costo_hora, y=[i + v for v in rng.uniform(-0.18, 0.18, len(d))], mode="markers", name=t,
            marker=dict(size=10, color=[COLOR_ESTADO[e] for e in d.estado_banca], opacity=0.9,
                        line=dict(color=SUPERFICIE, width=1.5)),
            customdata=np.stack([d.id_colaborador, d.estado_banca, d.puesto.fillna("")], axis=1),
            hovertemplate="%{customdata[0]} · %{customdata[1]}<br>%{customdata[2]}<br>"
                          "Costo %{x:$,.0f} por hora<extra></extra>"))
    fig.update_yaxes(tickvals=list(range(len(tipos))),
                     ticktext=[f"{t} ({(f.tipo_colaborador == t).sum()})" for t in tipos],
                     range=[-0.6, len(tipos) - 0.4])
    fig.update_xaxes(tickprefix="$", range=[0, max(f.costo_hora.max(), 50 * tc) * 1.12])
    fig = _base(fig, 290)
    fig.update_layout(margin=dict(t=28))
    return fig


def habilidades_por_estado(c):
    f = c[c.estado_banca.isin(["Asignado", "En banca", "Por confirmar"])]
    g = f.groupby("estado_banca").agg(promedio=("n_avanzado_experto", "mean"),
                                      personas=("id_colaborador", "count"),
                                      sin_ninguna=("n_avanzado_experto", lambda s: int((s == 0).sum())))
    g = g.reindex(["Asignado", "En banca", "Por confirmar"]).reset_index()
    fig = go.Figure(_barras(
        x=g.estado_banca, y=g.promedio, marker=dict(color=[COLOR_ESTADO[e] for e in g.estado_banca]),
        text=[f"{v:.1f} en promedio" for v in g.promedio], textposition="outside", cliponaxis=False,
        textfont=dict(color=TINTA, size=12.5), customdata=np.stack([g.personas, g.sin_ninguna], axis=1),
        hovertemplate="%{x}: %{y:.1f} habilidades avanzadas o expertas en promedio<br>"
                      "%{customdata[0]} personas, %{customdata[1]} sin ninguna<extra></extra>"))
    fig.update_yaxes(range=[0, g.promedio.max() * 1.32])
    fig.update_xaxes(ticktext=[f"{e}<br>({n} personas)" for e, n in zip(g.estado_banca, g.personas)],
                     tickvals=g.estado_banca)
    return _base(fig, 260, eje_valor="y"), g


def banca_por_tecnologia(c):
    f = c[c.estado_banca.isin(["En banca", "Por confirmar"])].copy()
    f["tecnologia_principal"] = f.tecnologia_principal.fillna("Sin habilidades avanzadas")
    g = f.pivot_table(index="tecnologia_principal", columns="estado_banca", values="id_colaborador",
                      aggfunc="count", fill_value=0)
    g["total"] = g.sum(axis=1)
    g = g.sort_values("total")
    fig = go.Figure()
    for e in ["En banca", "Por confirmar"]:
        if e in g:
            fig.add_trace(_barras(y=g.index, x=g[e], name=e, orientation="h",
                                  marker=dict(color=COLOR_ESTADO[e]),
                                  hovertemplate="%{y}<br>" + e + ": %{x} personas<extra></extra>"))
    fig.add_trace(go.Scatter(y=g.index, x=g.total, mode="text", text=g.total, textposition="middle right",
                             textfont=dict(color=TINTA, size=12.5), showlegend=False, hoverinfo="skip"))
    fig.update_layout(barmode="stack", legend=dict(traceorder="normal"))
    fig.update_xaxes(range=[0, g.total.max() * 1.18], dtick=5)
    return _base(fig, 80 + 30 * len(g), leyenda=True), g.reset_index()


def unica_persona(unicas):
    if unicas.empty:
        return vacia("Ninguna habilidad depende de una sola persona")
    g = unicas.groupby("tecnologia").agg(habilidades=("nombre_completo", "count"),
                                         personas=("id_colaborador", "nunique")) \
        .sort_values("habilidades").reset_index()
    fig = go.Figure(_barras(
        y=g.tecnologia, x=g.habilidades, orientation="h", marker=dict(color=COLOR_ESTADO["En banca"]),
        text=[f"{h} habilidad{'es' if h > 1 else ''}" for h in g.habilidades], textposition="outside",
        cliponaxis=False, textfont=dict(color=TINTA, size=12.5),
        hovertemplate="%{y}<br>%{x} habilidades que solo domina una persona<extra></extra>"))
    fig.update_xaxes(range=[0, g.habilidades.max() * 1.7], dtick=1)
    return _base(fig, 70 + 40 * len(g))


def capacidad(componentes):
    d = componentes.iloc[::-1]
    colores = {"En banca (sin proyecto)": COLOR_ESTADO["En banca"],
               "Por confirmar (sin tipo ni proyecto)": COLOR_ESTADO["Por confirmar"],
               "Asignados: horas no facturadas": COLOR_ESTADO["Asignado"]}
    fig = go.Figure(_barras(
        y=d.concepto, x=d.costo, orientation="h", marker=dict(color=[colores[c] for c in d.concepto]),
        text=[f"{mxn(v)}  ·  {n} persona{'' if n == 1 else 's'}" for v, n in zip(d.costo, d.personas)],
        textposition="outside", cliponaxis=False, textfont=dict(color=TINTA, size=12.5),
        hovertemplate="%{y}<br>%{x:$,.0f} al mes<extra></extra>"))
    fig.update_xaxes(tickprefix="$", tickformat="~s", range=[0, max(d.costo.max(), 1) * 1.6])
    return _base(fig, 200)


# ---------------- Calidad ----------------

def semaforo(a):
    g = a.semaforo.value_counts().reindex(["Verde", "Amarillo", "Rojo"]).fillna(0)
    total = g.sum()
    pie = {"Verde": "≥ 80%", "Amarillo": "50 a 79%", "Rojo": "< 50%"}
    fig = go.Figure(_barras(
        x=[f"{s}<br>{pie[s]} de campos" for s in g.index], y=g.values,
        marker=dict(color=[SEMAFORO[s] for s in g.index]),
        text=[f"{int(n)} registros · {n / total:.0%}" for n in g.values], textposition="outside",
        cliponaxis=False, textfont=dict(color=TINTA, size=12.5),
        hovertemplate="%{x}<br>%{y} registros<extra></extra>"))
    fig.update_yaxes(range=[0, g.max() * 1.25], dtick=10)
    return _base(fig, 290, eje_valor="y"), g


def campos(faltan):
    d = faltan.iloc[::-1]
    fig = go.Figure(_barras(
        y=d.campo, x=d.registros, orientation="h", marker=dict(color=SEMAFORO["Rojo"]),
        text=d.registros, textposition="outside", cliponaxis=False, textfont=dict(color=TINTA, size=12.5),
        hovertemplate="Falta %{y} en %{x} registros<extra></extra>"))
    fig.update_xaxes(range=[0, d.registros.max() * 1.22], dtick=5)
    return _base(fig, 70 + 36 * len(d))


# ---------------- Cotizador ----------------

def cascada(pasos):
    fig = go.Figure(go.Waterfall(
        x=pasos.corto, y=pasos.monto, measure=pasos.tipo,
        text=[mxn(v) for v in pasos.monto],
        textposition="outside", cliponaxis=False, textfont=dict(color=TINTA, size=12),
        connector=dict(line=dict(color=LINEA, width=1)),
        increasing=dict(marker=dict(color=COLOR_TARIFA[40])),
        decreasing=dict(marker=dict(color=COLOR_ESTADO["En banca"])),
        totals=dict(marker=dict(color=COLOR_ESTADO["Asignado"])),
        hovertemplate="%{x}<br>%{y:$,.0f}<extra></extra>"))
    fig.update_yaxes(tickprefix="$", tickformat="~s", range=[0, pasos.monto.iloc[-1] * 1.2])
    return _base(fig, 320, eje_valor="y")
