"""Carga el modelo estrella de OT a una base de datos de servidor.

Lee las 9 tablas que salieron de la etapa 5 (1a parte) en ../Etapa5_OT/datos_transformados,
crea el esquema de bd/modelo_fisico_servidor.sql y revisa que todo haya quedado completo.

    python cargar_bd.py                                   # SQLite: bd/ot_estrella.db (la que usa la app)
    python cargar_bd.py --url "postgresql://USUARIO:CLAVE@HOST:5432/postgres"   # PostgreSQL / Supabase

La URL de PostgreSQL no se guarda en ningún archivo: se pasa al correr el script.
"""
import argparse
import re
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, inspect, text

AQUI = Path(__file__).resolve().parent
ORDEN = ["dim_colaborador", "dim_proyecto", "dim_cliente", "dim_fecha", "dim_detalle_asignacion",
         "dim_calidad", "dim_habilidad", "fact_asignacion", "puente_colaborador_habilidad"]
VISTAS = ["v_asignacion", "v_habilidad_persona"]


def sentencias(sql):
    sin_comentarios = "\n".join(l.split("--")[0] for l in sql.splitlines())
    return [s.strip() for s in sin_comentarios.split(";") if s.strip()]


def tipos_enteros(sql):
    """Columnas INTEGER de cada tabla, para que pandas no las mande como 1.0."""
    enteros = {}
    for tabla, cuerpo in re.findall(r"CREATE TABLE (\w+) \((.*?)\n\);", sql, flags=re.S):
        enteros[tabla] = re.findall(r"^\s+(\w+)\s+INTEGER", cuerpo, flags=re.M)
    return enteros


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", default=f"sqlite:///{AQUI / 'bd' / 'ot_estrella.db'}")
    ap.add_argument("--csv", default=str(AQUI.parent / "Etapa5_OT" / "datos_transformados"))
    ap.add_argument("--reemplazar", action="store_true", help="borra las tablas si ya existen")
    args = ap.parse_args()

    ddl = (AQUI / "bd" / "modelo_fisico_servidor.sql").read_text(encoding="utf-8")
    enteros = tipos_enteros(ddl)
    motor = create_engine(args.url)
    es_sqlite = motor.dialect.name == "sqlite"
    if es_sqlite:
        Path(args.url.replace("sqlite:///", "")).parent.mkdir(parents=True, exist_ok=True)

    existentes = set(inspect(motor).get_table_names())
    with motor.begin() as con:
        if existentes & set(ORDEN):
            if not args.reemplazar:
                raise SystemExit("Las tablas ya existen. Usa --reemplazar para cargarlas de nuevo.")
            for v in VISTAS:
                con.execute(text(f"DROP VIEW IF EXISTS {v}"))
            for t in reversed(ORDEN):
                con.execute(text(f"DROP TABLE IF EXISTS {t}"))
        for s in sentencias(ddl):
            con.execute(text(s))

    for t in ORDEN:
        df = pd.read_csv(Path(args.csv) / f"{t}.csv", encoding="utf-8-sig")
        for c in enteros.get(t, []):
            if c in df:
                df[c] = df[c].astype("Int64")
        df.to_sql(t, motor, if_exists="append", index=False, chunksize=500,
                  method=None if es_sqlite else "multi")
        print(f"{t:32s}{len(df):>6,} renglones")

    with motor.connect() as con:
        q = lambda s: con.execute(text(s)).scalar()
        rotas = sum(q(f"SELECT COUNT(*) FROM fact_asignacion f LEFT JOIN {d} x ON x.{k} = f.{fk} WHERE x.{k} IS NULL")
                    for d, k, fk in [("dim_colaborador", "sk_colaborador", "sk_colaborador"),
                                     ("dim_proyecto", "sk_proyecto", "sk_proyecto"),
                                     ("dim_cliente", "sk_cliente", "sk_cliente"),
                                     ("dim_fecha", "sk_fecha", "sk_fecha_inicio"),
                                     ("dim_fecha", "sk_fecha", "sk_fecha_fin"),
                                     ("dim_fecha", "sk_fecha", "sk_fecha_corte"),
                                     ("dim_detalle_asignacion", "sk_detalle_asignacion", "sk_detalle_asignacion"),
                                     ("dim_calidad", "sk_calidad", "sk_calidad")])
        hechos, vista = q("SELECT COUNT(*) FROM fact_asignacion"), q("SELECT COUNT(*) FROM v_asignacion")
        puente, vista_h = q("SELECT COUNT(*) FROM puente_colaborador_habilidad"), q("SELECT COUNT(*) FROM v_habilidad_persona")
    print(f"\nLlaves foráneas rotas: {rotas}")
    print(f"Hechos {hechos} = renglones de la vista con INNER JOIN {vista}: {'sí' if hechos == vista else 'NO'}")
    print(f"Puente {puente} = vista de habilidades {vista_h}: {'sí' if puente == vista_h else 'NO'}")
    if rotas or hechos != vista or puente != vista_h:
        raise SystemExit("La carga no cuadra, revisa los CSV.")


if __name__ == "__main__":
    main()
