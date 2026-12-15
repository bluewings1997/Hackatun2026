# Primer Paso

**Donde otros buscan empleo, nosotros creamos oportunidades:** el problema de una pyme es la primera experiencia laboral de un joven.

![Un problema se divide en trabajos simples que dan experiencia](assets/portada-readme.svg)

Prototipo para el Desafío Hackathon Samsung 2026, línea 2: "Pymes que generan empleo".

## El problema

- **Jóvenes:** 24,4% de desocupación entre 15 y 24 años (INE, julio–septiembre 2026). 64% menciona la falta de experiencia como dificultad al buscar trabajo (Cadem, 2026, 300 casos).
- **Pymes:** tienen problemas, pero muchas veces no saben qué pedir ni a quién. Atendemos cinco áreas: finanzas, ventas, operación, legal y personas. Por ejemplo, rechazaron a 15% de las mipymes que pidieron un crédito, frente a 3% de las grandes (Ministerio de Economía, ELE-7, datos de 2022).

## Para quién

- **Camila (usuaria principal):** 22 años, estudió contabilidad y no tiene referencias laborales.
- **Rosa (clienta):** dueña de una pastelería, con poca costumbre de usar tecnología. Partimos por el comercio de barrio, el rubro con más empresas.
- **Quien contrata:** recibe el CV de Camila y quiere saber si es real.

## Qué hace

1. **Rosa cuenta su problema** con sus palabras.
2. **Un agente lo divide** en partes simples. Si duda, pregunta.
3. **Rosa valida** cada parte y aclara su pedido con seis preguntas.
4. **Ve sus cuentas:** cuánto pierde hoy, cuánto paga y qué le queda si mejora nada, la mitad o todo.
5. **Cada pedido se vuelve un trabajo pagado** para dos jóvenes. Rosa reserva el pago y ambas partes aceptan un acuerdo de reserva.
6. **Una guía revisa.** Si el tema es legal, tributario o laboral, firma un profesional titulado.
7. **Ambos evolucionan:** Camila suma habilidades y su CV Harvard crece. El negocio de Rosa queda más ordenado.
8. **Quien contrata comprueba el CV:** ve qué hizo Camila, quién lo revisó, qué dijo la pyme, a qué cargo se parece y qué le falta por vivir.

## Cómo ejecutarlo

Requiere Python 3.13. En Windows, desde la carpeta del proyecto:

```powershell
python -m venv .venv
```
```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
```
```powershell
.venv\Scripts\python.exe -m streamlit run app.py
```

Se abre en http://localhost:8501. Después de instalarlo, funciona sin internet y sin claves de API. La conversación por voz sí necesita ambas.

**Para la demo:** el menú "Recorrido" guía la historia en 5 pasos: Rosa pide ayuda, Camila trabaja, Marta revisa, Camila descarga su CV y una empresa lo comprueba. En "Opciones para presentar", "Terminar todos los trabajos" muestra el resultado final sin recorrer cada paso.

Pruebas y medición del agente:

```powershell
.venv\Scripts\python.exe -m pytest
```
```powershell
.venv\Scripts\python.exe evaluar_agente.py
```

## IA y análisis de datos

| Componente | Archivo | Cómo funciona |
|---|---|---|
| Agente | `primer_paso/agente.py` | Revisa límites, separa ideas, reconoce cada una, agrega pasos previos y ordena. Guarda sus pasos y los muestra |
| Reconocimiento de temas | `primer_paso/agente.py` | Modelo propio (TF-IDF y regresión logística) con 14 temas. No usa un modelo generativo: no inventa texto |
| Conversación por voz (opcional) | `primer_paso/voz.py`, `primer_paso/gemini.py` | Gemini escucha a la persona y la app le responde hablando. La voz propone y marca respuestas, pero no publica ni paga |
| División con IA externa (opcional) | `primer_paso/asistente_ia.py` | Gemini o Claude escriben las tareas para cada caso (nombre, pasos, resultado y horas) y las ubican en nuestro catálogo, que define límites, pago, guía y firma |
| Presupuesto máximo | `primer_paso/presupuesto.py` | Valor sugerido y mínimo según las horas. No deja avanzar si no alcanza para el pago mínimo por hora |
| Buen pedido | `primer_paso/pedidos.py` | Seis preguntas. Detecta frases vagas como "que quede bonito" y no deja publicar hasta aclararlas |
| Equipos | `primer_paso/equipos.py` | Evalúa todas las duplas: 60% crecimiento joven y 40% cobertura. No usa edad, nombre ni comuna |
| Finanzas | `primer_paso/finanzas.py` | Gastos sin respaldo, flujo mensual y caja a 6 meses en dos escenarios |
| Cuentas | `primer_paso/cifras.py` | Pérdida mensual, resultado a un año y pago líquido de cada joven |
| Forma de pago | `primer_paso/pago.py` | Reglas, no IA: boleta si importa el resultado, contrato si hay horario, pasaje aparte y pago mínimo por hora |
| Simulación | `primer_paso/viabilidad.py` | Proyecta 24 meses de formación de guías |

**Resultado del agente**, con 382 frases ficticias y validación cruzada:

| Medida | Resultado |
|---|---|
| Acierta el tema a la primera | 71% (al azar: 7%) |
| El tema correcto está entre las 3 opciones que ofrece | 90% |
| Responde sin preguntar | 71% de las veces, con 84% de acierto |

En 16 casos completos acertó todos los temas. Es una cifra optimista: los escribimos nosotros. Falta probarlo con pymes reales.

## Claves de IA (opcionales)

Sin claves, la app funciona completa con su modelo propio. Para activar la voz:

1. Copia `.env.example` con el nombre `.env`.
2. Pega tu clave en `GEMINI_API_KEY=` y vuelve a abrir la app.

Con una clave, el texto o la voz se envían a Google (o a Anthropic, si usas Claude). Al texto se le quitan antes correos, teléfonos y RUT; al audio no se le puede quitar nada, y por eso la pantalla pide no decir datos personales. En el plan gratuito, Google puede usar ese contenido para mejorar sus productos. Si la API falla, la app sigue con el modelo propio.

**Usarla desde el celular:** el micrófono solo funciona con `https`, así que hay que publicar la app. En [share.streamlit.io](https://share.streamlit.io), elige este repositorio, la rama `main` y el archivo `app.py`, y pega las claves en *Secrets* con este formato: `GEMINI_API_KEY = "tu-clave"`.

## Seguridad y bases legales

- **Acuerdo de reserva** en palabras simples, con sus leyes y una constancia de quién aceptó, cuándo y qué texto (`primer_paso/acuerdo.py`). Es un **borrador** que debe revisar una persona abogada.
- **No usa ClaveÚnica.** Una empresa privada necesita una habilitación legal expresa. La verificación de identidad está simulada.
- **Comprobante por trabajo:** quien recibe el CV escribe el código y ve si el trabajo es real.
- **Recomendaciones con respaldo:** solo de trabajos terminados y pagados. La app rechaza textos con montos, teléfonos, correos o el nombre del negocio.
- **Nunca pide claves** del SII ni del banco.
- Todas las personas, pymes, frases y montos son **ficticios**. Los cinco datos de la portada son públicos y citan su fuente (`datos/evidencia.json`).

Las fuentes están en [conceptualizacion_e_historias.md](conceptualizacion_e_historias.md).

## Límites

- Las cuentas de ganancia y pérdida son ejemplos con supuestos nuestros, no promesas. Rosa puede cambiarlos.
- El pago, la firma y la identidad están simulados. La información se borra al recargar la página.
- El análisis automático del trabajo funciona para facturas, caja y crédito. En los demás temas, el equipo escribe su resultado.
- Los niveles, porcentajes, precios y equivalencias con cargos son propuestas sin validar.

## Estructura

```
app.py                  Portada, menú y vista para quien contrata
pantallas/              Pantallas de negocio, joven y guía, con el estilo visual
primer_paso/            Lógica, separada de las pantallas
datos/                  Datos ficticios y evidencia pública con sus fuentes
assets/                 Ilustraciones propias
tests/                  Pruebas de reglas, cálculos y recorrido completo
evaluar_agente.py       Mide el acierto del agente
PRODUCT-BRIEF.md        Decisiones de producto, competencia, métricas y riesgos
conceptualizacion_e_historias.md   Investigación, historias de usuario y fuentes
```

El diseño se inspira en los principios de Samsung One UI. No usa su logo ni sus tipografías. El brief aplica métodos de [affaan-m/ECC](https://github.com/affaan-m/ECC) (licencia MIT).
