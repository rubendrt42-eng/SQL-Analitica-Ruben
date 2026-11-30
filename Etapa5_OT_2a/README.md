# Banca y proyectos de OT Consulting · Etapa 5 (2a parte)

Tablero en **Python + Plotly Dash** conectado al modelo dimensional de la etapa 5. Es la opción
*Python standalone* del Canvas: las tablas de hechos y dimensiones viven en la base de datos del
servidor, la app se conecta desde código y cada vista se abre con su propio botón y su propia
dirección web.

**Equipo 1 · TI2006B "Soporte analítico para la toma de decisiones" · Grupo 301 · Tec de Monterrey**
Socio formador: OT Consulting México · Corte de los datos: 16 de noviembre de 2026

- **Liga de la app: <https://ot-banca-proyectos.onrender.com>**
- Modelo dimensional y datos transformados: [`../Etapa5_OT`](../Etapa5_OT)

---

## Las cuatro vistas

| Vista | Dirección | Qué contiene |
|---|---|---|
| Dirección | `/direccion` | La portada. Abre con el resumen de los tres hallazgos y sigue con nómina, banca, margen por proyecto, utilidad por cliente y pronóstico (preguntas 4, 6, 8, 9, 10, 11) |
| Operación | `/operacion` | Liberaciones, buscador de talento, habilidades críticas y simulador de dedicación (preguntas 1, 2, 3, 5, 7) |
| Cotizador | `/cotizador` | El precio armado con el método de OT: costo + margen + riesgo + colchón de negociación |
| Calidad de los datos | `/calidad` | Semáforo de datos y los 3 puntos que pidió el socio (pregunta 12) |

El tablero está escrito para que lo lea la Dirección de OT: cada vista dice en una línea para qué
sirve, cada gráfica lleva un título en palabras llanas, y el número de pregunta del reto va como
etiqueta discreta a la derecha. La narrativa del reto no desapareció: vive en el resumen que abre
la portada, construido con los mismos datos del tablero.

En la barra negra de la izquierda están los **supuestos**: factor de costo administrativo, tarifa
de venta y tipo de cambio. Al cambiar cualquiera, las cuatro vistas se recalculan.

## Cómo correrla

```bash
cd Etapa5_OT_2a
pip install -r requirements.txt
python app.py
```

Abre <http://127.0.0.1:8050>. Para servirla como en producción:

```bash
gunicorn app:server --bind 0.0.0.0:8050
```

## Cómo se conecta a la base de datos

`datos.py` se conecta con **SQLAlchemy** y lee dos vistas del modelo estrella:

- `v_asignacion`: la tabla de hechos unida con sus 6 dimensiones. Todas las uniones son
  **INNER JOIN** y no se pierde ningún renglón, porque cada dimensión tiene su miembro
  "desconocido" (sk 0 para *Sin asignación* / *Sin cliente* / *No aplica*, sk −1 para *Sin fecha*).
- `v_habilidad_persona`: la tabla puente con `dim_colaborador` y `dim_habilidad`.

La dirección de la base sale de la variable de entorno **`DB_URL`**. Si no existe, usa
`bd/ot_estrella.db`, que viaja junto a la app en el servidor:

```bash
export DB_URL="postgresql+psycopg://USUARIO:CLAVE@HOST:5432/postgres"
python app.py
```

**Nunca se guardan credenciales en el repositorio**: la URL se pasa por variable de entorno o se
captura en el panel del servicio donde se publique.

Para cargar las 9 tablas en otra base desde los CSV de la etapa 5:

```bash
python cargar_bd.py                                                  # SQLite (bd/ot_estrella.db)
python cargar_bd.py --url "postgresql+psycopg://USUARIO:CLAVE@HOST:5432/postgres"
```

El script crea el esquema de `bd/modelo_fisico_servidor.sql`, carga los CSV y revisa que no haya
llaves foráneas rotas y que los hechos cuadren con los renglones de la vista.

## Cómo publicarla

**Render** (la que recomendamos; el `render.yaml` está en la raíz del repo, no en esta carpeta,
porque Render lo busca ahí):

1. New → Blueprint. Como el repositorio es público, basta con pegar su URL en
   *Public Git Repository*; no hace falta conectar la cuenta de GitHub.
   A mano sería New → Web Service con los datos de abajo.
2. Root Directory: `Etapa5_OT_2a`.
3. Build: `pip install -r requirements.txt` · Start: `gunicorn app:server --bind 0.0.0.0:$PORT`.
4. Si se va a usar PostgreSQL, agregar `DB_URL` en Environment. Sin eso, usa el SQLite del repo.

**Vercel** (alternativa; `vercel.json` y `api/index.py` ya están):
importar el repositorio y poner `Etapa5_OT_2a` como Root Directory.

## Capturas para el documento

```bash
python capturas.py
```

Levanta la app, recorre las cuatro vistas y guarda 27 imágenes al doble de resolución en
`capturas/`: `T1`–`T4` las vistas completas, `G01`–`G22` cada gráfica y tabla por separado, y
`R1_resumen` el bloque de hallazgos de la portada.

## Los archivos

| Archivo | Qué hace |
|---|---|
| `app.py` | Armazón: barra de navegación, supuestos y registro de páginas |
| `datos.py` | Conexión a la base y **toda** la lógica de negocio y los cálculos |
| `graficas.py` | Las gráficas de Plotly y los colores de toda la app |
| `ui.py` | Piezas de interfaz que se repiten (KPIs, tarjetas, tablas, «Ver datos») |
| `paginas/` | Una vista por archivo, cada una con su dirección web; `inicio.py` manda la raíz a Dirección |
| `assets/estilo.css` | El diseño; Dash lo carga solo |
| `bd/modelo_fisico_servidor.sql` | Esquema de las 9 tablas y las 2 vistas |
| `bd/ot_estrella.db` | La base SQLite ya cargada |
| `cargar_bd.py` | Carga los CSV de la etapa 5 a cualquier base de SQLAlchemy |
| `capturas.py` | Genera las 35 capturas del documento |

## Reglas de negocio y números de control

Costo mensual = sueldo total integrado × factor administrativo (**1.25**, confirmado por OT;
se puede cambiar a 1.20 o 1.30). Costo por hora = costo mensual ÷ 176 h. Ingreso = tarifa ×
tipo de cambio × horas del mes. Margen = (ingreso − costo) ÷ costo; la meta de OT es de 20 a 30%.

Con factor 1.25 y tarifa 45 USD/h la app debe dar exactamente:

| Indicador | Valor |
|---|---|
| Nómina mensual | $4,898,580 |
| Costo de la banca | $1,420,152 (22 personas) |
| % de la nómina en proyectos | 47.8% |
| Facturación de diciembre 2026 | $4,334,022 |
| Asignaciones activas | 31 |
| Habilidades que dependen de una sola persona | 5 |
| Registros en verde | 15 |

## Privacidad

Cada persona aparece solo con su **ID de la app (OTC###)**. No se publican nombres ni el esquema
de nómina, porque el repositorio es público.

## Lo que la app todavía no puede medir

La aplicación de OT no guarda horas por asignación, tarifa de venta ni el descuento negociado.
Por eso el dinero se trabaja con **tres escenarios** (40, 45 y 50 USD/h) en lugar de cifras
reales, y la utilización real no se puede calcular. En la vista *Calidad y captura* está la
propuesta de qué campos volver obligatorios y en qué pantalla capturar lo que falta.

## Por qué Render y no Vercel

Las dependencias pesan unos 218 MB (pandas 72, numpy 43, plotly 42, dash 33, SQLAlchemy 22) y el
plan gratis de Vercel corta en 250 MB descomprimidos por función, así que el build queda en el
límite y se pasa en cuanto se activa `psycopg` para PostgreSQL. Además Dash pide muchos archivos
estáticos por carga y en Vercel cada uno es una invocación. Por eso la app se publica en Render,
que corre un proceso normal con gunicorn; la configuración de Vercel queda en el repo como
alternativa.

En el plan gratis de Render el servicio se duerme a los 15 minutos sin visitas y tarda cerca de
50 segundos en despertar. Antes de una demostración conviene abrirlo unos minutos antes, o
dejarle un ping cada 10 minutos.
