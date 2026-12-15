# Product Brief: Primer Paso

Aplica los métodos `product-lens`, `plan-prd` y `product-capability` de [affaan-m/ECC](https://github.com/affaan-m/ECC) (licencia MIT). La evidencia con sus fuentes está en [conceptualizacion_e_historias.md](conceptualizacion_e_historias.md).

## Decisión

| Para | Recomendación | Motivo |
|---|---|---|
| **Prototipo de hoy** | **Avanzar** | El problema joven tiene evidencia y la idea se puede demostrar en un flujo corto |
| **Piloto con personas reales** | **Todavía no** | Falta saber si la pyme paga, si hay suficientes guías y profesionales, y cuál es la forma legal de contratar |

## 1. Diagnóstico de producto

**¿Para quién es?**
- Usuaria principal: **Camila, 22 años, técnica en contabilidad, sin referencias laborales.** Si hay que elegir, se decide a favor de ella.
- Cliente: **Rosa, dueña de una pyme** a la que le rechazaron un crédito.
- No es para: profesionales con trayectoria, empresas grandes, juicios ni urgencias legales.

**¿Cuál es el dolor?**
- Camila: 64% de los jóvenes encuestados menciona la falta de experiencia como dificultad al buscar trabajo.
- Rosa: el financiamiento es la demanda más mencionada, con 44,6%, en una encuesta a emprendedores.
- *Supuesto:* Rosa no sabe qué profesional necesita. Se valida con entrevistas.

**¿Qué hacen hoy?**
- Camila postula a portales y no tiene cómo demostrar lo que sabe.
- Rosa pregunta a conocidos, paga a alguien por hora o lo posterga. *Supuesto por validar.*

**¿Por qué ahora?**
- La desocupación juvenil llegó a 24,4%.
- El Congreso aprobó postergar la ley de datos personales a octubre de 2027, lo que da un plazo para prepararse (confirmar publicación).
- La IA permite convertir una descripción libre en una misión ordenada.

**¿Cómo sería la versión ideal?**
Cualquier pyme cuenta un problema y en 24 horas tiene un equipo guiado. Quien contrata reconoce el pasaporte como experiencia real, y quienes partieron como aprendices hoy guían a otros.

**¿Cuál es el MVP?**
Una misión completa de principio a fin: **"Prepárate para pedir financiamiento"**.

**¿Qué no estamos construyendo?**
Un portal de empleo, un marketplace abierto, un reemplazo de profesionales titulados ni un servicio que garantice créditos.

**¿Cómo sabremos que funciona?**
Ver la sección 4.

## 2. Hipótesis

> Creemos que **misiones pagadas, en equipo y con acompañamiento** ayudarán a **jóvenes sin referencias** a conseguir su primera oportunidad laboral, porque tendrán evidencia de su trabajo. Sabremos que es cierto si **al menos 30% consigue una entrevista o un empleo dentro de 90 días** de terminar una misión.

El 30% es una meta propuesta. No tenemos una línea base, así que el piloto debe incluir un grupo de comparación.

## 3. Priorización

Puntaje = impacto × confianza ÷ esfuerzo, cada uno de 1 a 5. Son estimaciones nuestras.

| Función | Impacto | Confianza | Esfuerzo | Puntaje | Hoy |
|---|---|---|---|---|---|
| Traducir el problema en una misión | 5 | 4 | 2 | **10,0** | Sí |
| Revisión de la guía y firma profesional | 4 | 4 | 2 | **8,0** | Sí |
| Pasaporte de experiencia | 5 | 3 | 2 | **7,5** | Sí |
| Armar el equipo con datos | 5 | 4 | 3 | **6,7** | Sí |
| Salud pyme antes y después | 3 | 3 | 2 | **4,5** | Versión simple |
| Ruta de Aprendiz a Guía (gamificación) | 4 | 3 | 2 | **6,0** | Sí |
| Vínculo con instituciones de educación | 4 | 2 | 4 | 2,0 | No |
| Chat conversacional | 3 | 2 | 3 | 2,0 | No |
| Cuentas e inicio de sesión | 1 | 5 | 3 | 1,7 | No |
| Pagos en línea | 3 | 2 | 5 | 1,2 | No |

**Cambio respecto del documento anterior:** en vez de tres misiones completas, conviene **una completa y dos que lleguen hasta mostrar el equipo** (datos personales y ventas). Se demuestra que no es un solo caso y baja el riesgo de que falle la demo.

## 4. Métricas

| Métrica | Meta del piloto | Cómo se mide |
|---|---|---|
| **Principal:** entrevista o empleo en 90 días | 30% | Seguimiento con consentimiento |
| Pymes que piden otra misión | 40% | Registro de la plataforma |
| Entregables aprobados en la primera o segunda revisión | 80% | Registro de la guía |
| Jóvenes listos que aceptan ser guías | 50% | Registro de la plataforma |
| **Resguardo:** misiones pagadas a tiempo | 100% | Comprobante de pago |

Todas las metas son propuestas por calibrar.

## 5. Contrato de reglas

**Siempre debe cumplirse:**
1. Ninguna misión se publica sin pago, plazo, alcance y al menos una habilidad por desarrollar.
2. No tener misiones previas nunca descarta a un joven.
3. El equipo cubre al menos 70% de las habilidades y todas las críticas.
4. La pyme solo recibe entregables revisados por la guía y firmados por un profesional titulado.
5. Nunca se pide ni se guarda la clave del SII o del banco.
6. El pasaporte no muestra datos confidenciales de la pyme, y cada joven decide con quién lo comparte.

**Estados de una misión:**

`Borrador → Publicada → Con equipo → En curso → En revisión → Aprobada → Cerrada`

Desde *En revisión* puede volver a *En curso* con comentarios.

**Datos (ficticios):**

| Entidad | Campos principales |
|---|---|
| Pyme | id, nombre, rubro, salud por área |
| Joven | id, especialidad, habilidades conocidas, habilidades demostradas, nivel |
| Guía | id, especialidad, misiones, equipos acompañados, evaluación, historia |
| Validador | nombre, profesión |
| Misión | id, pyme, problema, habilidades, críticas, pago, plazo, estado |
| Entregable | id, misión, quién lidera, quién apoya, estado, comentario de la guía |

**Traductor de problemas:** un modelo entrenado (TF-IDF y regresión logística) que funciona sin internet. Acierta 79% en validación cruzada con 148 frases ficticias. Si la confianza es baja, la pyme elige la misión. Reemplazó a la idea inicial de usar solo palabras clave.

## 6. Orden de construcción

Cada paso deja algo que se puede mostrar:

1. **Rosa escribe su problema y ve la misión.**
2. **Se arma el equipo** y se explica por qué eligió a cada persona.
3. **Marta revisa** y aprueba o devuelve el trabajo. **Ricardo firma.**
4. **Se actualizan** el pasaporte de Camila y la salud de la pyme.
5. Se agregan las otras dos misiones hasta el paso 2.
6. README, ensayo y video de respaldo.

**Estado:** el prototipo está construido. Falta publicar el repositorio, ensayar el pitch y grabar un video de respaldo.

## 7. Riesgos

| Riesgo | Probabilidad | Impacto | Qué hacer |
|---|---|---|---|
| La pyme no paga | Alta | Alto | Preguntar precio hoy. Alternativa: primera misión financiada por una institución |
| No hay suficientes guías | Media | Alto | Formarlos desde adentro (ver sección 9) y partir con unos 4 externos |
| No hay profesionales que firmen | Alta | Alto | Acuerdos con instituciones de educación. Formar guías no resuelve este punto |
| Se usa como trabajo barato | Media | Alto | Pago mínimo, alcance cerrado y evaluación a la pyme |
| Error legal o tributario | Media | Alto | Revisión profesional obligatoria y límites claros |
| El pasaporte no pesa al contratar | Media | Alto | Mostrarlo hoy a alguien que contrate |
| "Esto ya existe" | Alta | Medio | Mostrar problema traducido, equipo mixto, revisión y evidencia en una sola demo |

## 8. Validación rápida

| Preguntar a | Pregunta | Señal para seguir |
|---|---|---|
| 3 dueños de pymes | ¿Cuánto pagarías por resolver tu último problema administrativo con un equipo joven supervisado? | 2 de 3 dan un monto |
| 2 profesionales | ¿Validarías y firmarías una misión por $15.000? | 1 de 2 acepta |
| 2 personas que contratan | ¿Este pasaporte te haría llamar a alguien sin experiencia formal? | 1 de 2 dice que sí |

Son muy pocas respuestas para probar el modelo, pero sirven para detectar un problema grave y para contar en el pitch qué aprendieron.

## 9. Viabilidad de la gamificación

**Veredicto: viable, si la ruta termina en un rol pagado.** Los puntos por sí solos no sostienen el modelo. Que alguien sin experiencia pueda llegar a enseñar, sí le da sentido.

| Aspecto | Evaluación |
|---|---|
| Técnico | Viable. Usa datos que la misión ya genera |
| Producto | Viable. Misiones, niveles y evidencia son parte natural de la experiencia |
| Económico | Viable en parte. Reduce la necesidad de guías externos, pero no la de profesionales que firmen |
| Ético | Viable con reglas: nada de ranking, trabajo gratis ni puntos a cambio de pago |

**¿Se pueden formar suficientes guías?** Simulación a 24 meses con 10 misiones el primer mes, 5% de aumento mensual, 80% de jóvenes que continúa cada mes y 4 misiones mensuales por guía:

| Jóvenes listos que aceptan ser guías | Se sostiene con guías propios |
|---|---|
| 30% | No en 24 meses |
| 50% | Desde el mes 17 |
| 70% | Desde el mes 13 |

**Qué aprendimos:**
- La variable crítica es **cuántos aceptan ser guías**. Por eso el rol debe pagarse bien y dar reconocimiento.
- Crecer demasiado rápido lo rompe: con 10% de aumento mensual, no se sostiene en 24 meses.
- Un guía con 4 misiones al mes recibiría $60.000. Puede ser poco, y hay que validarlo.

Son supuestos, no predicciones. Se pueden cambiar en la pantalla "Evolución".
