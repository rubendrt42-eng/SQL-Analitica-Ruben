## 1. ¿Qué hicimos en esta etapa?

Durante la etapa 5, hemos elegido usar Python para llevar a cabo el proyecto, ya que entre las posibilidades que nos han sugerido el desafío se encontraban Tableau, Power BI y Python, pero debido a que algunos integrantes de nuestro grupo poseen Mac, nos resulta un tanto complicado usar Power BI Desktop, además de que con Tableau Public, no podemos establecer una conexión directa con nuestra base de datos.

De esta forma, optamos por programar una aplicación web en Python que podemos utilizar mediante una dirección web, que estará comunicada con nuestra base de datos, donde hemos construido el modelo estrella.

[https://ot-banca-proyectos.onrender.com](https://ot-banca-proyectos.onrender.com)

Hemos creado cuatro apartados en nuestra aplicación: Dirección, Operación, Cotizador y Calidad y captura. Cada apartado se orienta a un objetivo diferente y busca solucionar las necesidades que hemos encontrado en nuestro análisis.

Asimismo, hemos incluido los aportes que nos han dado de OT en nuestro encuentro intermedio, de los cuales destacamos los siguientes:

- Actualizar el factor administrativo del 20% al 25%.
- Incorporar el proceso que utilizan para cotizar proyectos.
- Ver cómo afecta a los proyectos si los consultores no dedican el 100% de su jornada de trabajo.
- Establecer los indicadores, campos obligatorios y nuevos datos que deberíamos guardar en nuestra aplicación.

Para obtener los resultados que exponemos aquí, hemos utilizado un factor de costo administrativo de 1,25, así como una tarifa de venta por hora de 45 dólares, de modo que estas serán las variables por defecto cuando ejecutamos nuestra aplicación.

Sin embargo, hemos incluido controles que permiten cambiar tanto el factor de costo administrativo como la tarifa de venta y el tipo de cambio de modo que los resultados se van modificando al momento para poder ver los diferentes escenarios.

## 2. ¿Qué tablas conectamos, de dónde vienen y cómo las preparamos?

Los datos que utilizamos son de la aplicación OT, que tiene como motor de base de datosFirebase, que, el día 16 de noviembre de 2026, exportamos en formato CSV con las 11 tablas de origen.

Posteriormente, en la etapa 3, limpiamos los datos y los pusimos en una sola tabla, para finalmente en la primera parte de la etapa 5, usarlos para armar el modelo estrella.

En esta segunda fase, importamos las nueve tablas del modelo en la base de datos usando el script cargar_bd.py. Con la estructura definida en el modelo_fisico_servidor.sql, este script crea las tablas, les pone las llaves primarias, secundarias y las restricciones correspondientes, las rellena de datos y verifica que no tengan llaves vacías.

| Tabla | Registros | Origen | Preparación realizada |
|---|---:|---|---|
| fact_asignacion | 76 | Asignaciones y colaboradores | Generamos un registro por colaborador activo y su asignación. Aquellos que no tienen proyecto se relacionan con «Sin asignación». |
| dim_colaborador | 75 | Colaboradores, roles y departamentos | Limpiamos campos, inferimos el tipo de colaborador, identificamos quién factura y clasificamos su estado. Para publicar la aplicación retiramos los nombres y esquemas de nómina. |
| dim_proyecto | 13 | Proyectos y asignaciones | Asignamos un código a cada proyecto, lo clasificamos por tipo e incluimos la opción «Sin asignación». |
| dim_cliente | 9 | Clientes | Asignamos códigos a los clientes e incluimos la opción «Sin cliente». |
| dim_fecha | 1,462 | Generada por el equipo | Creamos un calendario de 2025 a 2028, incluyendo «Sin fecha», para manejar las fechas de inicio, fin y corte. |
| dim_detalle_asignacion | 16 | Asignaciones | Integramos el rol en el proyecto, la vigencia, el tipo de asignación y los días restantes para su liberación. |
| dim_calidad | 18 | Etapa 3 | Incorporamos un semáforo de calidad y los campos faltantes de cada registro. |
| dim_habilidad | 71 | Habilidades | Organizamos las habilidades por código, tecnología y tipo. |
| puente_colaborador_habilidad | 1,276 | Matriz de habilidades | Transformamos las columnas de habilidades en registros individuales, eliminamos colaboradores dados de baja y convertimos los niveles a valores del 1 al 4. |

Para poder lanzar nuestra aplicación, utilizamos SQLite como base de datos, la cual está instalada en el mismo servidor donde corre la aplicación. Asimismo, también tenemos preparado el script para que podamos usar PostgreSQL en caso de que queramos hacerlo.

Tras probar con PostgreSQL 16 y ver que nos arroja los mismos resultados, sabemos que nuestra aplicación puede adaptarse a cualquier de los dos motores de base de datos, de modo que solo hay que cambiar la conexión para cada uno de ellos.

## 3. ¿Qué método usamos para unir la tabla de hechos con las dimensiones?

Para enlazar nuestra tabla de hechos con las dimensiones hemos optado por un INNER JOIN usando llaves surrogate, o también llamadas llaves sustitutas.

La tabla de hechos tiene un vínculo de varios a uno con cada dimensión. Con dim_fecha, hemos hecho tres uniones distintas para conocer la fecha de comienzo, la fecha de término y la fecha en la que se extrajeron los datos.

Para poder visualizar toda esta información fácilmente, creamos una vista llamada v_asignacion, de la que nuestra aplicación se nutre de datos.

Uno de los detalles que tuvimos que considerar es que, si bien el INNER JOIN nos permite hacer uniones perfectas, también podemos perder algunos registros si alguna llave no tiene coincidencia en alguna dimensión.

Para solucionar este inconveniente, hemos introducido registros tales como «Sin asignación», «Sin cliente» y «No se puede usar» con una llave de valor 0, además de un registro «Sin fecha» con llave de valor -1.

Con ello nos garantizamos que todos los registros tengan una llave de valor que se corresponde con un valor en la otra tabla, y tras hacer pruebas podemos comprobar que la tabla de hechos y la vista tienen exactamente los mismos 76 registros.

Respecto a las habilidades de los colaboradores, hemos empleado una tabla de unión, ya que un mismo colaborador puede tener varias habilidades y una habilidad puede estar vinculada a varios colaboradores.

Consultamos esta información mediante la vista v_habilidad_persona que nos devuelve los 1,276 registros que tiene nuestra tabla de unión.

## 4. ¿Qué métricas vienen de las tablas fuente y cuáles calculamos?

Al crear nuestra aplicación nos dimos cuenta de que, de entre toda la información necesaria para contestar a las preguntas del reto, no toda ella estaba disponible directamente en la aplicación de OT. Así, separamos la información que hemos sacado de las fuentes de origen, de aquella que hemos tenido que calcular por nuestra cuenta.

### Datos obtenidos directamente de la aplicación de OT

- Sueldo total integrado de cada colaborador.
- Fechas de inicio y fin de las asignaciones.
- Fecha de ingreso de los colaboradores.
- Nivel de dominio de cada habilidad.
- Con esta información podemos contar los colaboradores, las asignaciones, los proyectos y los clientes.

### Métricas calculadas por el equipo

| Métrica | Fórmula |
|---|---|
| Costo mensual | Sueldo integrado × 1.25 |
| Costo por hora | Costo mensual ÷ 176 horas |
| Horas mensuales por asignación | 176 horas × porcentaje de dedicación |
| Ingresos mensuales | Tarifa en USD × tipo de cambio × horas |
| Margen sobre el costo | (Ingreso − costo) ÷ costo |
| Utilidad | Ingreso − costo |

También calculamos el coste de la banca, el tiempo que queda para que acabe una asignación, los periodos de liberación, el grado de calidad de los registros, el número de habilidades avanzadas que tiene un colaborador y su tecnología principal.

### Supuestos utilizados

A partir de la información que nos compartió OT, utilizamos un factor administrativo de 1.25 y un margen objetivo del 20% al 30%.

También incorporamos su metodología de cotización, que considera el costo del colaborador, un margen de utilidad, un porcentaje de riesgo y un porcentaje adicional del 2% al 3% para negociación.

Dado que en la aplicación de OT actualmente no queda registrada la tarifa de venta por hora, hemos usado tres escenarios para analizar, que son 40, 45 y 50 USD por hora, y hemos aplicado un tipo de cambio de 18,55 MXN por cada dólar.

## 5. ¿Cómo quedaron los tableros?

### Dirección

![Vista Dirección](capturas/T2_direccion.png)

Este apartado está especialmente diseñado para las personas que toman las decisiones de tipo financiero en OT.

Lo que queremos que puedan hacer es saber cuánto les cuesta mantener la operación de la empresa, qué parte de su nómina se dedica a proyectos, cuánto les cuesta mantener la banca de colaboradores sin asignación y qué proyectos o clientes son los más rentables.

En la parte superior colocamos cinco indicadores principales:

| Indicador | Resultado |
|---|---:|
| Nómina mensual | $4.90 millones |
| Nómina financiada por proyectos | 47.8% |
| Costo mensual de la banca | $1.42 millones |
| Facturación estimada para diciembre | $4.33 millones |
| Margen de los colaboradores asignados | 85% |

Además de esto, ofrecemos una proyección de facturación para los siguientes seis meses y un listado de los consultores más rentables.

### Operación

![Vista Operación](capturas/T3_operacion.png)

Este apartado de la aplicación se ha pensado para los responsables de gestionar y asignar a los colaboradores de OT.

Aquí pueden ver cuáles están disponibles, cuándo acaban sus asignaciones y cuáles son sus conocimientos, así como utilizar un buscador para filtrar por habilidades, nivel, estado de disponibilidad y coste de los mismos.

Otro aspecto relevante que consideramos para este apartado fue conocer las habilidades que solo un colaborador tiene dentro de OT, de manera que la empresa puede tener un problema si ese colaborador se marcha de la compañía.

Por último, también incorporamos un simulador de dedicación de tiempo de trabajo y una funcionalidad que permite añadir los colaboradores seleccionados directamente al apartado de cotización de la aplicación.

### Cotizador

![Vista Cotizador](capturas/T4_cotizador.png)

Basándonos en lo que nos explicó OT en la reunión intermedia, creamos un cotizador que permite calcular el precio de un proyecto a partir de los colaboradores que participarán en él.

Se selecciona a los colaboradores, se indica el porcentaje de su tiempo que dedicarán, cuánto durará el proyecto y se modifican los porcentajes de margen de beneficio, riesgo y descuento por negociación.

Con esto, la aplicación se encarga de calcular el coste de todo el equipo de proyecto, el coste mensual del proyecto, el coste total del mismo y la tarifa promedio por hora en dólares para cada colaborador.

### Calidad y captura

![Vista Calidad y captura](capturas/T5_calidad.png)

En este último apartado de la aplicación, lo que buscamos es responder a todas las peticiones que nos hizo OT en su reunión con nosotros.

Aparte de dar a conocer el estado actual de los datos, sugerimos los campos que tienen que ser obligatorios, los datos adicionales que convendría tener, y los indicadores que servirían para mejorar las decisiones de la organización.

Del mismo modo, organizamos los indicadores en función de su confiabilidad, dado que algunos se basan en suposiciones o se sustentan en datos incompletos.

## 6. ¿Qué nos dice cada gráfica y tabla?

### Vista Dirección

#### 6.1. ¿Dónde se gasta el dinero de los sueldos de cada mes? (Preguntas 4 y 6)

![G01_nomina_por_estado](capturas/G01_nomina_por_estado.png)

El objetivo de este gráfico es conocer cómo se distribuye el dinero que OT dedica cada mes a pagar su nómina.

Se distribuye de la siguiente manera:

- El 49% va a los 30 colaboradores que están en un proyecto, lo que cuesta $2.41 millones.
- El 29% se destina a los 22 colaboradores que se hallan en banca, que tienen un costo de $1.42 millones.
- El 18% corresponde a los 15 colaboradores pendientes de confirmar, lo que tiene un costo de $864 mil.
- El 4% restante es para el personal no facturable, con un coste de $209 mil.

Nos llamó la atención que alrededor de la mitad de la nómina vaya a personas que no tienen un proyecto o que no podemos confirmar si están generando dinero.

Si los 15 colaboradores que se hallan pendientes de confirmar estuviesen en banca, el coste podría llegar a unos $2.28 millones mensuales.

#### 6.2. La banca con el factor que utiliza OT

![G02_banca_por_factor](capturas/G02_banca_por_factor.png)

En este gráfico analizamos cómo cambia el coste de mantener a los colaboradores en banca según el factor administrativo que se utilice.

Anteriormente se usaba un factor de 1.20, con el cual el coste mensual era de $1.36 millones. Sin embargo, después de reunirse con OT, se cambió este factor a 1.25, lo que hizo que el costo se incrementara a $1.42 millones.

Es una diferencia de unos $57 mil al mes, o sea, unos $682 mil al año.

OT comentó también que este factor hace tiempo que no se actualizaba y que quieren revisarlo cada seis meses. Por eso creemos que sería útil incluir un gráfico que muestre de forma rápida el efecto financiero de cualquier cambio.

#### 6.3. ¿Cuál es el margen por proyecto con las tres tarifas? (Pregunta 8)

![G03_margen_por_proyecto](capturas/G03_margen_por_proyecto.png)

En este gráfico se compara el margen de los proyectos con las tres tarifas: 40, 45 y 50 USD por hora. También se añade una franja que muestra el margen objetivo de OT, entre el 20% y el 30%.

Los cuatro proyectos que tienen colaboradores asignados superan este objetivo, incluso con la tarifa más baja.

El proyecto de Asignación indefinida de METALSA es el que tiene el margen más bajo. Además, es el más grande, con 18 personas asignadas y un costo mensual de unos $1.55 millones. Su margen va de un 45% a un 63% cuando se pasa de una tarifa de 40 a 45 USD por hora.

El proyecto de Migración eBs de Allegion, en cambio, tiene unos márgenes superiores al 200% en los tres casos. El motivo de ello es, principalmente, que el costo de sus colaboradores por hora es muy bajo, aunque consideramos que es necesario validar este dato con OT antes de tomar una decisión.

Se constata, también, que de los 12 proyectos que figuran en el catálogo, sólo cuatro tienen colaboradores asignados. Hay, además, incoherencias entre el estado de algunos proyectos y sus asignaciones, por lo que estimamos que sería conveniente examinar la forma de actualizar esa información.

#### 6.4. Utilidad mensual por cliente (Pregunta 9)

![G04_utilidad_por_cliente](capturas/G04_utilidad_por_cliente.png)

En este gráfico se identifican los clientes que producen más beneficios para OT y se comparan sus márgenes.

| Cliente | Utilidad mensual | Margen |
|---|---:|---:|
| METALSA | $1.32 millones | 67% |
| Allegion | $528 mil | 256% |
| Grupo Daltile | $147 mil | 80% |

Se observa que METALSA aporta unas dos terceras partes del beneficio de cada mes. Si bien esto es bueno por la cantidad de negocio que representa, también puede generar una cierta dependencia de un solo cliente.

Por otro lado, Allegion tiene el margen más alto, aunque su beneficio total sea menor.

Con esta información, OT puede saber tanto los clientes que producen más beneficios como los que resultan más rentables respecto de sus costes.

#### 6.5. Utilidad mensual por tipo de proyecto (Pregunta 9)

![G05_utilidad_por_tipo](capturas/G05_utilidad_por_tipo.png)

En este gráfico se compara el beneficio que generan los tres tipos de proyectos que están registrados en la aplicación.

| Tipo de proyecto | Utilidad mensual | Margen |
|---|---:|---:|
| Asignación de recursos | $980 mil | 63% |
| Implementaciones | $675 mil | 173% |
| Pólizas de soporte | $336 mil | 84% |

Se comprueba que la asignación de recursos es la que genera más beneficios, debido sobre todo a que hay más colaboradores asignados.

Sin embargo, las implementaciones presentan un margen considerablemente superior.

Esto muestra que el proyecto que da más beneficios no es, necesariamente, el más rentable según sus costes. Pensamos que esta comparación puede servir para que OT analice qué tipo de proyectos le conviene promover.

#### 6.6. Facturación esperada contra el costo del equipo (Pregunta 11)

![G06_facturacion_esperada](capturas/G06_facturacion_esperada.png)

En este gráfico, se hace una previsión de los próximos seis meses a partir de las asignaciones que se mantienen activas cada periodo.

En diciembre se registran 31 asignaciones activas, con un volumen de negocios de unos $4.33 millones y un coste de unos $2.34 millones.

En enero, el número de asignaciones baja a 28, pues tres colaboradores del proyecto Marazzi acaban su asignación el 1 de enero de 2027. Esto supone un descenso de unos $331 mil de facturación mensual.

Después de enero, la previsión se mantiene relativamente estable, pero no significa, de manera obligatoria, que OT siga con esos mismos ingresos; 24 de las 31 asignaciones no tienen un fin previsto o se hallan registradas de forma indefinida.

De ahí que consideramos que esta proyección sea una buena primera aproximación, pero que podría ser mucho más precisa si hubiese unas fechas de fin actualizadas.

#### 6.7. Los 10 consultores que más utilidad generan (Pregunta 10)

![G07_top10_utilidad](capturas/G07_top10_utilidad.png)

En este gráfico, se muestran los diez colaboradores que más beneficios dan al mes con una tarifa de 45 USD por hora.

Los cuatro primeros puestos corresponden al proyecto Migración eBs. El primero es el colaborador OTC107 con un beneficio previsto de unos $129 mil al mes y un margen del 738%.

Esto se explica porque tiene un coste por hora muy bajo, de unos $100 pesos. Sin embargo, al tener un margen tan alto, creemos que sería conveniente comprobar si el salario que figura está bien.

Debemos tener en cuenta también que estamos utilizando la misma tarifa de venta para todos los colaboradores; por lo tanto, las diferencias en los beneficios son fruto, principalmente, de sus costes y no, de forma obligatoria, del precio que de verdad tiene su venta.

Por último, tres de los diez colaboradores con más beneficios no tienen asignado su cargo dentro de la aplicación.

### Vista Operación

#### 6.8. ¿Cuándo se liberan las asignaciones? (Pregunta 5)

![G08_liberaciones](capturas/G08_liberaciones.png)

Con este gráfico, queremos ver cuándo quedarán libres los colaboradores que hoy en día están asignados a un proyecto.

Encontramos que:

- Ninguna asignación finaliza en los próximos 30 días.
- Tres finalizan entre los próximos 31 y 60 días.
- Ninguna finaliza entre los próximos 61 y 90 días.
- Cuatro finalizan después de 90 días.
- Los 24 restantes son indefinidos o no tienen una fecha de fin de asignación.

Se descubre, con esto, que OT no conoce la fecha de finalización de unas 80% de sus asignaciones.

Si tuviesen este dato, creemos que les resultaría de mucha ayuda para diseñar nuevos proyectos y evitar que los colaboradores pasen demasiado tiempo sin estar asignados a un proyecto.

#### 6.9. ¿Quién se libera y cuándo? (Pregunta 5)

![G09_quien_se_libera](capturas/G09_quien_se_libera.png)

Además, con el gráfico anterior se añade una línea de tiempo con las siete asignaciones que sí tienen una fecha de finalización.

Los colaboradores OTC014, OTC050 y OTC095, que están en el proyecto Marazzi, terminan su asignación el 1 de enero de 2027.

En cambio, los colaboradores OTC104, OTC105 y OTC106 del proyecto Migración eBs acaban el 1 de julio de 2027 y OTC107, el 1 de julio de 2028.

La finalidad de esta gráfica es que OT se adelante a estas fechas para que pueda iniciar la búsqueda de nuevas oportunidades para sus colaboradores, antes de que terminen los proyectos en los que están involucrados.

#### 6.10. Buscador de talento (Pregunta 3)

![G10_buscador_talento](capturas/G10_buscador_talento.png)

Este buscador lo desarrollamos para facilitar la búsqueda de colaboradores que cumplen con los requisitos de un proyecto.

Por ejemplo, buscamos personas con un conocimiento avanzado o experto de Oracle Fusion Cloud y que estén en banca o pendientes de confirmar.

Encontramos diez resultados. De ellos, OTC046 tiene diez habilidades, OTC026 y OTC071 tienen nueve cada uno.

Sin embargo, a pesar de que estos últimos dos colaboradores tienen las mismas habilidades, el costo por hora es muy diferente: OTC026 cuesta $303 pesos y OTC071 cuesta $583 pesos.

A través de este ejemplo, nos dimos cuenta de que el buscador nos puede ayudar a comparar perfiles, no solo en base a los conocimientos que tienen, sino también en base al costo que representan para un proyecto.

Una vez seleccionados los colaboradores, podemos enviarlos directamente al cotizador.

#### 6.11. Habilidades que dependen de una sola persona (Pregunta 2)

![G11_habilidad_una_persona](capturas/G11_habilidad_una_persona.png)

En esta gráfica, identificamos las habilidades que solo son dominadas por una persona a nivel avanzado o experto.

Encontramos cinco habilidades distribuidas entre cuatro colaboradores:

| Habilidad | Colaborador |
|---|---|
| XTR | OTC026 |
| eBTAX | OTC026 |
| Landed Cost | OTC078 |
| MFG | OTC094 |
| OCI | OTC071 |

Lo que nos llamó la atención fue que tres de estos cuatro colaboradores están en banca.

Este es un riesgo para OT, porque si uno de estos colaboradores se va de la empresa, se podría perder también el conocimiento que tiene de estas habilidades. Al mismo tiempo, es una oportunidad comercial porque son perfiles especializados que podrían asignarse a nuevos proyectos.

También identificamos seis habilidades que ningún colaborador domina a nivel avanzado: OPM, TALEO, OBI, FUSE, empatía y resolución de conflictos.

Creemos que esta información nos puede ayudar a definir planes de capacitación y transferencia de conocimientos dentro de la empresa.

#### 6.12. ¿Los colaboradores en banca están menos preparados?

![G12_habilidades_por_estado](capturas/G12_habilidades_por_estado.png)

En un principio pensamos que los colaboradores que están en banca podrían tener menos habilidades que aquellos que ya tienen un proyecto asignado. Sin embargo, cuando analizamos los datos, vimos otra cosa.

| Estado | Promedio de habilidades avanzadas o expertas |
|---|---:|
| En banca | 8.1 |
| Asignados | 4.2 |
| Por confirmar | 6.0 |

Los colaboradores que están en banca tienen el promedio más alto de habilidades avanzadas.

Sin embargo, también vimos que diez de los 22 colaboradores que están en banca no tienen habilidades registradas. Esto quiere decir que hay un pequeño grupo de personas con su matriz de habilidades completa que está haciendo subir el promedio general.

Por lo tanto, no podemos asegurar que todos los colaboradores que están en banca están mejor preparados. Lo que sí podemos identificar es que existen perfiles con capacidades importantes que no están siendo aprovechadas en este momento.

Esto nos hace pensar que el problema puede estar más relacionado con la asignación de recursos que con la falta de preparación.

#### 6.13. Costo por hora de cada persona facturable (Pregunta 1)

![G13_costo_por_hora](capturas/G13_costo_por_hora.png)

En esta gráfica, mostramos el costo por hora de las 52 personas que identificamos como facturables y lo comparamos con tres escenarios de tarifa.

| Tarifa en dólares | Equivalente en pesos |
|---|---:|
| 40 USD | $742 |
| 45 USD | $835 |
| 50 USD | $928 |

Vimos que el costo promedio por hora de un consultor es de $377 pesos, el de un consultor cuyo tipo fue inferido es de $508 pesos y el de un gerente es de $535 pesos.

También identificamos cuatro colaboradores cuyo costo es mayor que $742 pesos por hora: OTC009, OTC044, OTC089 y OTC097.

Esto quiere decir que, si OT cobrara 40 USD por hora por estos colaboradores, estaría perdiendo dinero. En el caso de OTC089, su costo incluso supera la tarifa de 45 USD por hora.

Por otro lado, encontramos costos muy bajos, como el de un colaborador que cuesta $53 pesos por hora. Creemos que es importante validar estos valores, ya que pueden deberse a un error al capturar los sueldos.

#### 6.14. ¿Qué saben hacer los colaboradores que no tienen proyecto?

![G14_banca_por_tecnologia](capturas/G14_banca_por_tecnologia.png)

Para esta gráfica, analizamos la tecnología principal de las 37 personas que están en banca o pendientes de confirmar.

Vimos que 15 colaboradores tienen como tecnología principal Oracle, diez de ellos trabajan con Oracle eBS y cinco con Oracle Fusion Cloud. Además, ocho colaboradores están especializados en plataformas tecnológicas.

Esto es importante porque muchas de estas habilidades coinciden con los servicios que ofrece OT.

Por otro lado, encontramos 13 personas que no tienen registrada ninguna habilidad avanzada, por lo que resulta difícil saber qué tipo de proyecto pueden hacer.

A partir de esto, identificamos dos necesidades: usar comercialmente a los colaboradores cuyas habilidades ya conocemos y actualizar la información de los colaboradores que todavía no tienen una matriz de habilidades completa.

#### 6.15. Simulador de dedicación (Pregunta 7)

![G15_simulador_dedicacion](capturas/G15_simulador_dedicacion.png)

Durante la reunión, OT nos preguntó algo que nos pareció interesante: ¿qué pasa cuando un colaborador trabaja solo tres o cuatro horas al día, pero la empresa le paga una jornada completa?

En este momento, su aplicación no registra las horas reales que dedica cada colaborador a un proyecto. Por eso, asumimos que los consultores tienen una dedicación del 100%, mientras que los gerentes tienen una dedicación del 25% por cada proyecto que administran.

Con estas suposiciones, obtuvimos un costo de capacidad pagada, pero no facturada, de $2.35 millones de pesos mensuales, que es aproximadamente el 48% de la nómina.

Luego, usamos el simulador para bajar la dedicación de los consultores del 100% al 80%. En este escenario, el costo de capacidad no facturada aumenta a $2.80 millones de pesos mensuales.

Además, vimos que una reducción de diez puntos porcentuales en la dedicación representa aproximadamente $228 mil de pesos adicionales de capacidad no facturada al mes.

Esto nos hizo entender la importancia de registrar las horas reales de trabajo, ya que en este momento OT podría estar asumiendo costos que no puede identificar con la información que tiene.

En cuanto a la pregunta sobre colaboradores con una dedicación mayor que el 100%, nuestro modelo no identificó ninguno bajo las suposiciones que usamos. Solo encontramos a un gerente que trabaja en dos proyectos al mismo tiempo.

### Vista Cotizador

#### 6.16. Equipo y supuestos

![G16_cotizador_entradas](capturas/G16_cotizador_entradas.png)

Para el cotizador, creamos una sección donde el usuario puede configurar las características del equipo que va a trabajar en un proyecto.

Dentro de esta sección, se puede elegir a los colaboradores, cambiar su porcentaje de dedicación, definir la duración del proyecto y decidir si se va a usar el costo real de cada persona o una tarifa estándar.

También agregamos controles para definir los porcentajes de margen, riesgo y negociación.

Por ejemplo, elegimos a los colaboradores OTC026 y OTC071, que tienen conocimientos en Oracle Cloud y que actualmente están en banca.

La intención es mostrar cómo OT puede usar la información que tiene para cotizar nuevos proyectos, usando a sus propios colaboradores.

#### 6.17. De sueldo a precio

![G17_cotizador_cascada](capturas/G17_cotizador_cascada.png)

Para explicar de forma más visual cómo se llega al precio de un proyecto, agregamos una gráfica de cascada.

Tomando como ejemplo a los dos colaboradores anteriores, con una dedicación del 100% durante seis meses, obtuvimos los siguientes resultados:

| Concepto | Resultado |
|---|---|
| Sueldo mensual del equipo | $125 mil |
| Costo administrativo | $31 mil |
| Costo mensual total | $156 mil |
| Margen aplicado | 25% |
| Riesgo | 5% |
| Porcentaje de negociación | 3% |
| Precio mensual | $211 mil |
| Precio total del proyecto | $1.26 millones |
| Tarifa promedio por hora | 32.3 USD |

Lo interesante de este ejercicio es que obtuvimos una tarifa menor que los 40 USD por hora que OT usa como referencia.

Incluso si se aplicara todo el descuento de negociación, el margen sobre el costo sería del 31.2%, que está por encima del objetivo que se estableció.

También hicimos el ejercicio usando una tarifa estándar de 40 USD como costo base. En este caso, el precio final subió a 54.1 USD por hora.

Esto nos permitió ver que conocer el costo real de los colaboradores puede darle a OT más flexibilidad cuando negocia y cotiza un proyecto.

### Vista Calidad y captura

#### 6.18. ¿Qué tan completos están los registros? (Pregunta 12)

![G18_semaforo](capturas/G18_semaforo.png)

Para evaluar la calidad de la información, creamos un semáforo que clasifica los registros de acuerdo con su porcentaje de completitud.

| Clasificación | Criterio | Registros | Porcentaje |
|---|---|---:|---:|
| Verde | 80% o más | 15 | 20% |
| Amarillo | Entre 50% y 79% | 51 | 67% |
| Rojo | Menos del 50% | 10 | 13% |

Vimos que solo uno de cada cinco registros tiene un nivel de completitud que consideramos adecuado.

Esto nos pareció relevante porque, aunque podemos generar diferentes indicadores y análisis, su confiabilidad depende directamente de la calidad de los datos que se registran.

Por todo esto, nos parece que uno de los objetivos de OT debe ser el de mejorar la recolección de los datos.

#### 6.19. Campos que más faltan (Pregunta 12)

![G19_campos_faltantes](capturas/G19_campos_faltantes.png)

Además de clasificar los registros, identificamos qué campos tienen un mayor porcentaje de datos faltantes.

| Campo | Registros incompletos |
|---|---:|
| Puesto | 29 |
| Rol dentro del proyecto | 29 |
| Habilidades | 28 |
| Fecha de inicio de asignación | 21 |
| Fecha de fin de asignación | 6 |
| Precio | 5 |

Queremos con esta gráfica que OT pueda ver por dónde comenzar a mejorar la calidad de su información.

Creemos que completando estos campos se conseguiría una mejor visión de lo que son capaces los colaboradores, se facilitaría su asignación y se conseguirían previsiones financieras más ajustadas.

#### 6.20. Campos que deben ser obligatorios

![G20_campos_obligatorios](capturas/G20_campos_obligatorios.png)

Un requerimiento explícito que tuvimos de OT fue el de determinar qué campos deben ser de obligado cumplimiento en su aplicación.

Para satisfacer esta necesidad hemos elaborado una tabla en la que detallamos el campo, la pantalla donde se debe capturar, la mejora propuesta y el indicador que se verá favorecido con esa información.

Así, consideramos que el puesto en un proyecto debe elegirse de un catálogo, y no como un texto libre.

Sugerimos también que se exija que sea obligatorio el campo tipo de colaborador, porque hoy hay quince personas cuyo estado no ha sido confirmado.

Con relación a la fecha de término de un proyecto, recomendamos que se pueda poner un indicador de que es indefinido. Así se podrá separar entre un proyecto que no tiene fecha de fin y otro donde solo se olvidó incluir el dato.

#### 6.21. Datos que actualmente no existen y hacen falta

![G21_datos_nuevos](capturas/G21_datos_nuevos.png)

Otro pedido que nos hicieron desde OT fue determinar qué datos no se registran actualmente pero que ayudarían a mejorar sus análisis.

Luego de haber estudiado los datos y hecho los ejercicios con los paneles, descubrimos estas necesidades:

- Registra las horas o porcentaje de dedicación de cada empleado por proyecto.
- Incorporar las horas de trabajo semanales.
- Registrar el precio real de venta de cada proyecto.
- Capturar los porcentajes de riesgo y negociación.
- Definir tarifas estándar por tipo de consultor.
- Registrar el factor administrativo en la configuración de la aplicación.
- Incluir el valor y la fecha estimada de los proyectos que van a empezar.

Por cada dato especificamos su valor, la pantalla en la que debe ser cargado, quién es el responsable de cargarlo y cada cuánto tiempo hay que actualizarlo.

Creemos que si se incluyen estos campos, los indicadores ya no van a depender tanto de supuestos y se van a parecer más a lo que ocurre en realidad con la operación de OT.

#### 6.22. Indicadores (KPIs) y qué tan confiables son actualmente

![G22_kpis](capturas/G22_kpis.png)

Finalmente, sugerimos diez indicadores con los que OT podría monitorear su negocio y su situación financiera.

Definimos sus fórmulas y obtuvimos los valores actuales. Además, los clasificamos de acuerdo con la confiabilidad de los datos con los que contamos.

| Indicador | Nivel de confiabilidad |
|---|---|
| Porcentaje de nómina destinado a proyectos | Confiable |
| Costo de la banca | Confiable |
| Habilidades que dependen de una sola persona | Confiable |
| Porcentaje de registros en verde | Confiable |
| Colaboradores pendientes de confirmar | Parcialmente confiable |
| Utilidad por proyecto | Parcialmente confiable |
| Facturación esperada | Parcialmente confiable |
| Liberación de colaboradores | Parcialmente confiable |
| Utilización real del tiempo | No disponible |
| Utilidad real después de la negociación | No disponible |

Descubrimos que se pueden obtener cuatro indicadores con un nivel de confianza adecuado, cuatro más que dependen de supuestos o de información incompleta, y dos más que no se pueden obtener todavía.

Esto nos hizo comprender que no alcanza con proponer indicadores; también tenemos que asegurarnos de que la empresa tiene la información necesaria para calcularlos correctamente.

## 7. ¿Cómo quedó la historia?

Decidimos que la historia no estuviera en una pantalla aparte, sino que fuera el recorrido por los tableros en el orden en que lo leería alguien de OT. Cada vista termina con un bloque que dice en qué paso vas, del 1 al 4, y un botón para pasar a la siguiente. Así la aplicación se puede leer de corrido, como una presentación, o se puede entrar directo a la vista que más interese.

Paso 1, Dirección. Arriba de todo están los tres hallazgos más importantes sobre el dinero: 22 personas sin proyecto cuestan $1.42 millones al mes, el 29% de la nómina; todos los proyectos pasan la meta de margen, pero el más apretado, «Asignación indefinida», deja 45% cobrando 40 USD por hora; y la facturación baja $331 mil en enero porque terminan tres asignaciones y no hay con qué reponerlas.

![H1_hallazgos_direccion](capturas/H1_hallazgos_direccion.png)

Paso 2, Operación. De ahí pasamos a quién está libre y qué sabe hacer, con otros tres hallazgos: OT no sabe cuándo se libera el 77% de su gente, porque 24 de 31 asignaciones son indefinidas o no tienen fecha de fin; cinco habilidades dependen de una sola persona, y tres de esas cuatro personas están en banca; y la banca está partida en dos, porque 15 de las 37 personas sin proyecto son de Oracle, pero de otras 13 no sabemos qué saben.

![H2_hallazgos_operacion](capturas/H2_hallazgos_operacion.png)

Paso 3, Cotizador. Con esa gente disponible, el siguiente paso es ponerle precio a un equipo usando el método de OT.

Paso 4, Calidad y captura. La historia termina con lo que falta capturar para que estos números dejen de depender de supuestos.

De este modo, los resultados no aparecen como gráficas sueltas, sino como una sola historia: cuánto cuesta la banca, quién está disponible, cuánto cobrar por esa gente y qué datos hacen falta para decidir mejor.

### Opiniones de personas interesadas

- **Persona 1 - Estudiante de 5to semestre de Ingeniería en Ciencia de Datos**

  Considera que la información está bien distribuida pero el gráfico de “En qué se va la nómina cada mes” podría estar mejor redactado el que representa cada columna.

- **Persona 2 - Estudiante de 5to semestre de Ingeniería en Ciencia de Datos**

  Considera que la información es entendible y los gráficos se entienden pero todavía se pueden poner un poco más claros.

- **Persona 3 - Estudiante de 5to semestre de Ingeniería Físico Industrial**

  “Se ve bonito el acomodo y claro, buena elección de colores y paleta. Lo que se me hace raro es que los números tienen cómo un título explicativo, que si llega a cambiar la situación pues no vería como actualiza.”

## 8. ¿Qué conclusiones sacamos al interactuar con los tableros?

Después de realizar diferentes pruebas y cambiar los supuestos de la aplicación (factor administrativo, tarifa de venta y dedicación), llegamos a las siguientes conclusiones:

- La banca es el problema más caro. Con el factor de 1.25 que nos confirmó OT, las 22 personas sin proyecto cuestan $1.42 millones al mes, $57 mil más que con el 1.20 que usábamos. Si los 15 colaboradores por confirmar resultan ser consultores sin proyecto, el costo llegaría a unos $2.28 millones al mes.
- La tarifa sí importa. Al bajar la tarifa de 45 a 40 USD por hora, la facturación de diciembre pasa de $4.33 a $3.85 millones y el margen de lo asignado baja de 85% a 64%. Todos los proyectos siguen arriba de la meta, pero cuatro colaboradores (OTC009, OTC044, OTC089 y OTC097) costarían más de lo que se cobra por ellos.
- Hay costo que hoy no se ve. Si los consultores asignados en realidad trabajan al 80% de su jornada, la capacidad pagada que no se factura sube de $2.35 a $2.80 millones al mes. Cada 10 puntos de dedicación son unos $228 mil al mes, y hoy no se pueden medir porque la app no guarda horas.
- Antes de contratar, conviene buscar en la banca. Hay 15 personas de Oracle sin proyecto, y tres de las cuatro personas que tienen una habilidad que nadie más domina están en banca. Con el buscador encontramos a dos consultores de Oracle Cloud en banca que, cotizados con el método de OT, salen en $211 mil al mes, unos 32 USD por hora con margen, riesgo y negociación incluidos. Eso queda debajo de la referencia de 40 USD, así que hay espacio para negociar.
- Los datos limitan todo lo demás. Solo uno de cada cinco registros está completo, 24 de 31 asignaciones no tienen fecha de fin y la app no guarda horas ni tarifa de venta. Mientras eso no cambie, varios indicadores se pueden estimar, pero no medir.

Por eso, nuestras recomendaciones para OT son: definir el tipo de los 15 colaboradores por confirmar; volver obligatorios el rol, el puesto, las fechas y las habilidades en las pantallas de captura; registrar las horas o el porcentaje de dedicación por asignación; y traer del CRM la tarifa de venta y las oportunidades, para que los márgenes y el pronóstico dejen de depender de escenarios.
