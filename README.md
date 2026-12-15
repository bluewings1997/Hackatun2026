# Primer Paso

**El problema de una pyme es la primera experiencia laboral de un joven.**

Prototipo para el Desafío Hackathon Samsung 2026, línea 2: "Pymes que generan empleo".

## El problema

- **Jóvenes:** 24,4% de desocupación entre 15 y 24 años (INE, julio–septiembre 2026). 64% menciona la falta de experiencia como dificultad al buscar trabajo (Cadem, 2026, 300 casos).
- **Pymes:** tienen problemas tributarios, legales o de ventas, y muchas veces no saben a quién acudir.

## Para quién

- **Camila (usuaria principal):** joven con estudios, sin referencias laborales.
- **Rosa (clienta):** dueña de una pyme a la que le rechazaron un crédito.

## Qué hace

1. **Problema:** la pyme lo cuenta con sus palabras y recibe una misión con pago, plazo y límites.
2. **Equipo:** se arma una dupla de especialidades distintas que cumple la misión y crece con ella.
3. **Trabajo:** los jóvenes entregan, una guía revisa y un profesional titulado firma.
4. **Resultados:** el joven obtiene un pasaporte de experiencia y la pyme ve su avance.
5. **Evolución:** muestra el camino de Aprendiz a Guía y simula si el modelo se sostiene.

La misión de financiamiento recorre todo el proceso. Las de datos personales y ventas llegan hasta el equipo.

## Cómo ejecutarlo

Requiere Python 3.13. En Windows, desde la carpeta del proyecto:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

Se abre en http://localhost:8501. Después de instalarlo, funciona sin internet.

```powershell
.venv\Scripts\python.exe -m pytest
.venv\Scripts\python.exe evaluar_traductor.py
```

## IA y análisis de datos

| Componente | Archivo | Cómo funciona |
|---|---|---|
| Traductor de problemas | `primer_paso/traductor.py` | TF-IDF y regresión logística. Si no está seguro, pide ayuda. Los casos judiciales se derivan |
| Armador de equipos | `primer_paso/equipos.py` | Evalúa todas las duplas: 60% crecimiento joven y 40% cobertura |
| Análisis financiero | `primer_paso/finanzas.py` | Gastos sin respaldo, flujo mensual y caja proyectada en dos escenarios |
| Simulación de guías | `primer_paso/evolucion.py` | Proyecta 24 meses de formación de guías |

**Resultado del traductor:** 79% de acierto en validación cruzada con 148 frases ficticias. Cuando responde sin pedir ayuda (82% de las veces), acierta 83%. Elegir al azar entre cuatro opciones daría 25%. Con frases reales de pymes, el resultado podría ser distinto.

## Gamificación

Aprendiz → Junior → Referente → **Guía**. Quien hoy enseña partió sin experiencia.

- Se sube con trabajo aprobado, no con puntos.
- Corregir después de un comentario suma.
- No hay ranking, y los puntos no influyen en qué misiones se recomiendan.
- Los puntos nunca reemplazan el pago.

## Datos y privacidad

Todas las personas, pymes, cifras y frases son **ficticias**. No hay datos personales reales.

Con personas reales, el sistema:
- pediría consentimiento y guardaría solo lo necesario;
- nunca pediría claves del SII ni del banco;
- daría acceso a los documentos solo durante la misión;
- dejaría que cada joven decida con quién comparte su pasaporte, que no incluye el nombre ni las cifras de la pyme.

## Límites

- Los porcentajes, niveles, precios y supuestos de la simulación son propuestas sin validar.
- La proyección de caja es una estimación simple, no una recomendación financiera.
- El pago, la firma y la entrega están simulados, y la información se borra al recargar la página.

## Estructura

```
app.py                  Pantallas
primer_paso/            Lógica, separada de las pantallas
datos/                  Datos ficticios
tests/                  Pruebas de reglas, cálculos y demo completa
evaluar_traductor.py    Mide el acierto del traductor
PRODUCT-BRIEF.md        Decisiones de producto, métricas y riesgos
conceptualizacion_e_historias.md   Investigación, fuentes e historias
```

El brief aplica métodos de [affaan-m/ECC](https://github.com/affaan-m/ECC) (licencia MIT).
