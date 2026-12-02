# Banca y proyectos de OT Consulting · Etapa 5 (2a parte)

Tablero en **Python + Plotly Dash** conectado al modelo dimensional de la etapa 5. Es la opción
*Python standalone* del Canvas: las tablas de hechos y dimensiones viven en la base de datos del
servidor, la app se conecta a ella desde código, y cada vista se abre con su propio botón y su
propia dirección web.

## **▶ Abrir el tablero: <https://ot-banca-proyectos.onrender.com>**

> **La primera carga puede tardar hasta un minuto.** El servicio está en el plan gratuito de
> Render, que lo duerme después de 15 minutos sin visitas. Si la página parece trabada, es que
> está despertando: dale tiempo. Conviene abrirla unos minutos antes de una presentación.

## Entregables de esta etapa

| Entregable | Dónde |
|---|---|
| **Documento (parte B)**: tablas conectadas, tipo de unión, métricas, capturas de cada tablero y de cada gráfica con su interpretación, historia, opiniones y conclusiones | [Documento_Etapa5_OT_2a.pdf](Documento_Etapa5_OT_2a.pdf) · [versión en Markdown](Documento_Etapa5_OT_2a.md) |
| **App en Python publicada** con un botón por vista (parte A) | <https://ot-banca-proyectos.onrender.com> |
| Código de la app y conexión a la base | esta carpeta (`app.py`, `datos.py`, `paginas/`, `bd/`) |
| Capturas de los tableros y gráficas | [capturas/](capturas) |

**Equipo 1 · TI2006B "Soporte analítico para la toma de decisiones" · Grupo 301**

| Integrante | Matrícula |
|---|---|
| Erika Esquivel Correa | A00841206 |
| Iván Fundora Velasco | A01198822 |
| Julen Benages Díaz | A01832758 |
| Rubén David Rodríguez Treviño | A01198984 |
| Javier Barrón Vargas | A00842507 |

Socio formador: OT Consulting México · Corte de los datos: **16 de noviembre de 2026**
Modelo dimensional y datos transformados: [`../Etapa5_OT`](../Etapa5_OT)

---

## Las cuatro vistas

El tablero se lee como un recorrido: cada vista abre con las tarjetas de hallazgos y cierra con un
botón que lleva a la siguiente. Esa es la historia que pide el reto, construida con los tableros.

| # | Vista | Dirección | Qué responde |
|---|---|---|---|
| 1 | **Dirección** | `/direccion` | En qué se va el dinero. Nómina por estado, costo de la banca, margen por proyecto, utilidad por cliente y por tipo, facturación esperada y los 10 consultores que más dejan. **Preguntas 4, 6, 8, 9, 10 y 11.** |
| 2 | **Operación** | `/operacion` | Quién está libre, qué sabe hacer y cuándo se libera. Liberaciones, buscador de talento, habilidades críticas, costo por hora y simulador de dedicación. **Preguntas 1, 2, 3, 5 y 7.** |
| 3 | **Cotizador** | `/cotizador` | Cuánto cobrar por un equipo, con el método de OT: costo + margen + riesgo + colchón para negociar. |
| 4 | **Calidad y captura** | `/calidad` | Qué tan confiables son los números y qué falta capturar. Semáforo de datos y los tres puntos que pidió el socio. **Pregunta 12.** |

En la barra negra de la izquierda están los **supuestos**: factor de costo administrativo, tarifa
de venta y tipo de cambio. Al cambiar cualquiera, las cuatro vistas se recalculan.

## Cómo se conecta a la base de datos

`datos.py` se conecta con **SQLAlchemy** y lee dos vistas del modelo estrella:

- `v_asignacion`: la tabla de hechos unida con sus 6 dimensiones. Todas las uniones son
  **INNER JOIN** y no se pierde ningún renglón, porque cada dimensión tiene su miembro
  "desconocido" (sk 0 para *Sin asignación* / *Sin cliente* / *No aplica*, sk −1 para *Sin fecha*).
- `v_habilidad_persona`: la tabla puente con `dim_colaborador` y `dim_habilidad`.

La dirección de la base sale de la variable de entorno **`DB_URL`**. Si no existe, la app usa
`bd/ot_estrella.db`, el SQLite que viaja junto a ella en el servidor:

```bash
export DB_URL="postgresql+psycopg://USUARIO:CLAVE@HOST:5432/postgres"
```

**Nunca se guardan credenciales en el repositorio**: la URL se pasa por variable de entorno o se
captura en el panel del servicio donde esté publicada.

Para cargar las 9 tablas en otra base desde los CSV de la etapa 5:

```bash
python cargar_bd.py
```

```bash
python cargar_bd.py --url "postgresql+psycopg://USUARIO:CLAVE@HOST:5432/postgres"
```

`cargar_bd.py` crea el esquema de `bd/modelo_fisico_servidor.sql`, carga los CSV y verifica que no
haya llaves foráneas rotas y que los hechos cuadren con los renglones de la vista.

## Cómo correrla en tu computadora

```bash
cd Etapa5_OT_2a
```

```bash
pip install -r requirements.txt
```

```bash
python app.py
```

Abre <http://127.0.0.1:8050>. Para servirla como en producción:

```bash
gunicorn app:server --bind 0.0.0.0:8050
```

## Cómo sacar las capturas

```bash
python capturas.py
```

Levanta la app sola, recorre las cuatro vistas y guarda **28 imágenes** al doble de resolución en
`capturas/`:

- `T2`–`T5`: cada vista completa.
- `H1`, `H2`: el bloque de tarjetas de hallazgos de Dirección y de Operación.
- `G01`–`G22`: cada gráfica y cada tabla por separado.

Para usar una app que ya esté corriendo: `python capturas.py --url http://127.0.0.1:8050`.

## Los archivos

| Archivo | Qué hace |
|---|---|
| `app.py` | Armazón: barra de navegación, supuestos y registro de páginas |
| `datos.py` | Conexión a la base y **toda** la lógica de negocio y los cálculos |
| `graficas.py` | Las gráficas de Plotly y los colores de toda la app |
| `ui.py` | Piezas que se repiten: KPIs, hallazgos, tarjetas, tablas, «Ver datos» y el cierre de cada vista |
| `paginas/` | Una vista por archivo; `inicio.py` manda la raíz a Dirección |
| `assets/estilo.css` | El diseño; Dash lo carga solo |
| `bd/modelo_fisico_servidor.sql` | Esquema de las 9 tablas y las 2 vistas |
| `bd/ot_estrella.db` | La base SQLite ya cargada |
| `cargar_bd.py` | Carga los CSV de la etapa 5 a cualquier base de SQLAlchemy |
| `capturas.py` | Genera las 28 capturas del documento |

## Reglas de negocio y números de control

Costo mensual = sueldo total integrado × factor administrativo (**1.25**, confirmado por OT;
se puede cambiar a 1.20 o 1.30). Costo por hora = costo mensual ÷ 176 h. Ingreso = tarifa ×
tipo de cambio × horas del mes. Margen = (ingreso − costo) ÷ costo; la meta de OT es de 20 a 30%.

Con factor **1.25** y tarifa **45 USD/h** la app debe dar exactamente:

| Indicador | Valor |
|---|---|
| Nómina mensual | $4.90 M |
| Está en proyectos | 47.8% |
| Costo de la banca | $1.42 M (22 personas) |
| Facturación de diciembre 2026 | $4.33 M |
| Margen de lo asignado | 85% |

Y cambiando los supuestos:

| Caso | Valor |
|---|---|
| Tarifa 40 USD/h · facturación de diciembre | $3.85 M |
| Tarifa 40 USD/h · margen de lo asignado | 64% |
| Simulador de dedicación al 80% | $2.80 M de capacidad pagada sin facturar |
| Cotizador: OTC026 + OTC071 al 100%, 6 meses | $211 mil al mes · 32.3 USD/h |

## Privacidad

Cada persona aparece solo con su **ID de la app (OTC###)**. No se publican nombres ni el esquema
de nómina, porque el repositorio y la app son públicos.

## Lo que la app todavía no puede medir

La aplicación de OT no guarda horas por asignación ni el descuento negociado, y su tarifa de venta
vive hoy en el CRM. Por eso el dinero se trabaja con **tres escenarios** (40, 45 y 50 USD/h) en
lugar de cifras reales, y la utilización real no se puede calcular. En la vista *Calidad y captura*
está la propuesta de qué campos volver obligatorios y de dónde traer lo que falta.
