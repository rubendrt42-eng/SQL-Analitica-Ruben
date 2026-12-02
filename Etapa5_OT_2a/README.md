# Etapa 5: Modelo dimensional físico y mecanismos de análisis (2a parte)

**Equipo 1**, Soporte analítico para la toma de decisiones (TI2006B, Gpo 301)

Socio formador: OT Consulting México

- Rubén David Rodríguez Treviño (A01198984)
- Erika Esquivel Correa (A00841206)
- Iván Fundora Velasco (A01198822)
- Julen Benages Díaz (A01832758)
- Javier Barrón Vargas (A00842507)

## Entregables

| Entregable | Archivo |
|---|---|
| Documento | [Avance_Etapa5_2a_Equipo1.pdf](Avance_Etapa5_2a_Equipo1.pdf) |
| Aplicación publicada | https://ot-banca-proyectos.onrender.com |
| Código de la aplicación | esta carpeta |

La aplicación está hecha en Python (Dash) y lee el modelo estrella de la etapa 5 desde la base de datos `bd/ot_estrella.db`. Tiene cuatro vistas: Dirección, Operación, Cotizador y Calidad y captura. La primera vez que se abre puede tardar alrededor de un minuto en cargar.

## Para correrla localmente

```bash
pip install -r requirements.txt
python app.py
```

Después se abre http://127.0.0.1:8050
