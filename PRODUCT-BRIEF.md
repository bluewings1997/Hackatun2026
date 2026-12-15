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
- Rosa: rechazaron a 15% de las mipymes que pidieron un crédito, frente a 3% de las grandes [22].
- *Supuesto:* Rosa no sabe qué profesional necesita. Se valida con entrevistas.

**¿Qué hacen hoy?**
- Camila postula a portales y no tiene cómo demostrar lo que sabe.
- Rosa pregunta a conocidos, paga a alguien por hora o lo posterga. *Supuesto por validar.*

**¿Por qué ahora?**
- La desocupación juvenil llegó a 24,4%.
- La nueva ley de datos personales rige desde el 15 de octubre de 2027 (Ley 21.855), lo que da un plazo para prepararse.
- La IA permite dividir una descripción libre en pedidos claros.

**¿Cómo sería la versión ideal?**
Cualquier pyme cuenta un problema y en 24 horas tiene un equipo guiado. Quien contrata reconoce el CV comprobable como experiencia real, y quienes partieron como aprendices hoy guían a otros.

**¿Cuál es el MVP?**
Un problema completo de principio a fin: **"El banco me rechazó el crédito"**, dividido en cuatro pedidos. El agente reconoce 14 temas.

**¿Por dónde partimos?**
- **Rubro:** comercio de barrio, el 35% de las empresas formales de la encuesta ELE-7 [22].
- **Áreas:** cinco. Finanzas es la puerta de entrada. Ventas y operación hacen que la pyme vuelva. Legal tiene plazo hasta octubre de 2027. Personas lleva al empleo.

**¿Qué no estamos construyendo?**
Un portal de empleo, un marketplace abierto, un reemplazo de profesionales titulados ni un servicio que garantice créditos.

**¿Cómo sabremos que funciona?**
Ver la sección 4.

## 2. Hipótesis

> Creemos que **misiones pagadas, en equipo y con acompañamiento** ayudarán a **jóvenes sin referencias** a conseguir su primera oportunidad laboral, porque tendrán evidencia de su trabajo. Sabremos que es cierto si **al menos 30% consigue una entrevista o un empleo dentro de 90 días** de terminar una misión.

El 30% es una meta propuesta. No tenemos una línea base, así que el piloto debe incluir un grupo de comparación.

## 3. Competencia y propuesta de valor

Revisamos los sitios el 15-12-2026. Las cifras son las que publica cada uno.

| Sitio | Qué hace | Qué rescatamos | Qué falta que nosotros sí hacemos |
|---|---|---|---|
| [JobPlace](https://jobplace.cl) | Desafíos de empresas para equipos de distintas carreras, con insignias verificables | Doble aprobación y comprobante verificable | Parte de un desafío ya definido. Su portada no menciona pago |
| [Tasky](https://tasky.cl) | Trabajos puntuales y prácticas para universitarios | Evidencia y seguimiento de cada trabajo | La empresa ya sabe qué perfil necesita |
| [PublicaTuPyme](https://publicatupyme.cl) | Vitrina de pymes y bolsa de turnos | Pyme verificada y entrada gratuita | No divide problemas ni acompaña a un equipo |
| [ChileConverge](https://www.chileconverge.cl) | Comunidad, cursos y mentorías para pymes | Posible canal para llegar a pymes y guías | No entrega trabajo hecho por jóvenes |

**Nuestra diferencia en una frase:** la pyme no necesita saber qué pedir, y el joven no necesita experiencia previa.

**JobPlace es lo más parecido.** Si el jurado pregunta, la respuesta es: ellos parten de una empresa con un desafío definido. Nosotros partimos de una dueña que solo sabe que algo anda mal.

**¿Y un marketplace con recomendaciones?** Sirve cuando la pyme sabe qué pedir y a quién elegir, y favorece a quien ya tiene reputación. Nosotros dividimos el problema y acompañamos a quien parte sin ella. También usamos recomendaciones, pero solo de trabajos terminados y pagados, y sin nombres ni cifras del negocio. Ellos tienen dos ventajas: son más fáciles de explicar y pueden crecer sin guías.

**"Es solo una pyme, no es lo mismo que una empresa".** Es cierto, y la app lo dice. Quien recibe el CV ve la tarea que hizo, a qué cargo se parece y qué le falta por vivir.
- 29% de las empresas menciona currículums con datos falsos entre sus barreras para contratar [26]. Nuestro código muestra si el trabajo es real.
- En un experimento en Sudáfrica, postular con una carta de referencia aumentó 60% los llamados [27]. Falta probarlo en Chile.
- Las mipymes concentran 48% de los empleos del país [29].

**Aristas que todavía debemos reforzar:**
1. **Alianza con una institución de educación**, que confirme estudios y aporte guías.
2. **Paso al empleo:** hoy la pyme puede ofrecer otro trabajo, una práctica o un contrato. Falta medir cuántas lo hacen.
3. **Precio:** comprobar si una pyme paga entre $60.000 y $80.000 por pedido.

## Priorización

Puntaje = impacto × confianza ÷ esfuerzo, cada uno de 1 a 5. Son estimaciones nuestras.

| Función | Impacto | Confianza | Esfuerzo | Puntaje | Hoy |
|---|---|---|---|---|---|
| Dividir el problema y validarlo | 5 | 4 | 2 | **10,0** | Sí |
| Revisión de la guía y firma profesional | 4 | 4 | 2 | **8,0** | Sí |
| Cuentas de ganancia y pérdida | 4 | 3 | 1 | **12,0** | Sí, con ejemplos |
| CV Harvard que crece, con comprobante | 5 | 3 | 2 | **7,5** | Sí |
| Armar el equipo con datos | 5 | 4 | 3 | **6,7** | Sí |
| Acuerdo de reserva | 4 | 3 | 2 | **6,0** | Sí, borrador |
| Ruta de Aprendiz a Guía | 4 | 3 | 2 | **6,0** | Sí |
| Verificar identidad y estudios | 4 | 3 | 4 | 3,0 | Simulado |
| Hablar en vez de escribir | 4 | 3 | 3 | 4,0 | Dictado de Windows |
| Pagos en línea | 3 | 2 | 5 | 1,2 | No |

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
1. Ningún pedido se publica si alguna de sus seis preguntas no está clara.
2. No tener misiones previas nunca descarta a un joven.
3. El equipo cubre al menos 60% de las habilidades. Quien lidera conoce la más importante.
4. La pyme solo recibe trabajos revisados por la guía. Lo legal, tributario y laboral lleva además firma de un profesional titulado.
5. Nunca se pide ni se guarda la clave del SII o del banco.
6. El CV no muestra el nombre ni las cifras de la pyme, y cada joven decide con quién lo comparte.
7. Nadie ve información de la pyme sin identidad confirmada y acuerdo de reserva aceptado.
8. Toda cuenta de ganancia muestra también el caso en que se pierde lo pagado.
9. Ningún trabajo parte sin el pago reservado ni paga menos de $3.818 por hora.
10. Si la pyme necesita horario fijo, no se publica: corresponde un contrato.
11. Solo se puede recomendar un trabajo terminado y pagado.

**Estados de un trabajo:**

`Publicado → En curso → En revisión → Revisado → Aprobado → Cerrado`

Desde *En revisión* puede volver a *En curso* con comentarios. Para partir exige identidad y acuerdo. Para aprobar exige la firma, si corresponde. Para cerrar exige el pago.

**¿Modelo propio o IA generalista?** Un modelo propio para reconocer el problema, porque se mide, se repite igual y no envía datos de la pyme a otros. Desde el 15-12-2026 se puede sumar una IA generalista (Gemini) para conversar por voz con quienes no escriben cómodamente y dividir el caso. Solo elige tareas de nuestro catálogo, con aviso en pantalla, y el modelo propio queda de respaldo. **La IA no elige personas ni decide pagos o temas legales:** eso lo hacen reglas a la vista y personas.

**Agente:** modelo propio que funciona sin internet. Acierta 71% a la primera y tiene el tema correcto entre sus tres opciones 90% de las veces, con 382 frases ficticias. Si duda, pregunta. La dueña siempre decide.

## 6. Identidad y bases legales

**¿Podemos usar ClaveÚnica? Hoy no.** Solo pueden hacerlo entidades públicas y privadas con una habilitación legal expresa [13]. El Ministerio de Hacienda advierte además que pedirla sin autorización para evaluaciones laborales no está permitido [14]. Por eso la app no la pide ni la imita.

| Alternativa | Qué confirma | Qué falta |
|---|---|---|
| Prestador autorizado de firma electrónica | Que la persona es quien dice ser | Convenio y costo |
| Institución de educación | Que estudia o estudió ahí | Alianza |
| Organismo público aliado | Identidad con ClaveÚnica, en su propio sitio | Convenio y base legal |

La identidad no prueba antecedentes ni capacidades. Para eso están la guía, la firma y los comprobantes.

**Qué respalda el acuerdo de reserva.** Leímos los artículos en Ley Chile el 15-12-2026:

| Promesa | Norma |
|---|---|
| Cumplir lo acordado, de buena fe | Código Civil, arts. 1545 y 1546 |
| Reparar el daño si no se cumple | Código Civil, art. 1556 |
| No revelar información valiosa del negocio | Ley de Propiedad Industrial, arts. 86 y 87 |
| Sanción penal por revelar secretos comerciales | Código Penal, art. 284 bis |
| Cuidar los datos de los clientes, también al terminar | Ley 19.628, arts. 4, 7, 9 y 11 |
| Usar los datos solo para lo encargado | Ley 21.719, art. 15 bis, desde el 15-10-2027 |
| Aceptar por internet vale como firmar | Ley 19.799, art. 3 |

**Por qué el acuerdo importa:** la ley protege un secreto comercial solo si el negocio tomó medidas razonables para cuidarlo. Aceptar este acuerdo es una de esas medidas.

**Qué debe revisar una persona abogada:**
- El texto completo y el plazo de 2 años, que es una propuesta nuestra.
- Si el trabajo corresponde a honorarios o contrato, y si se aplica la ley de trabajadores de plataformas digitales.
- Si conviene firma electrónica avanzada en los trabajos con información sensible, porque prueba más que un clic.

## 7. Cómo se paga

**La regla:** boleta para trabajos por resultado, contrato si hay horario, y viático solo para devolver gastos.

| Caso | Forma de pago | En la app |
|---|---|---|
| Trabajo puntual, sin horario ni jefatura | Boleta de honorarios. Retención de 15,25% en 2026 [15] | Camino principal |
| Horario fijo, órdenes o continuidad | Contrato de trabajo, por días o jornada parcial | No se publica. Ofrece ayuda para preparar el contrato |
| Práctica exigida por la carrera | Convenio. La pyme da colación y movilización, o un monto equivalente | Opción al terminar |
| Deben ir al negocio | Boleta más devolución del pasaje, hasta $3.000 por persona | Se suma aparte |

**Flexit**, la app del grupo Falabella, ofrece contrato, cotizaciones y pago semanal [17]. Calza con turnos que tienen horario. Nosotros entregamos un resultado, por eso partimos con boleta y pasamos a contrato cuando la pyme quiere continuidad.

**Por qué el viático no reemplaza el pago:** cubre traslado, comida o alojamiento, no trabajo. En un oficio sobre honorarios en el Estado, el SII lo trató como un "honorario adicional" [18].

**Recorrido del dinero:** Rosa reserva el pago → la guía aprueba → el profesional firma → Rosa recibe el trabajo → se paga a cada persona contra su boleta. Quien no ha iniciado actividades puede usar una boleta de terceros, que emite quien paga [19].

**Pago mínimo por hora:** $553.553 ÷ 174 + 20% = $3.818. Es la fórmula que rige para las plataformas digitales [20], con el sueldo mínimo informado por la prensa [21]. Nuestros trabajos pagan entre $5.688 y $6.562 por hora, antes del descuento.

**Lo que falta resolver:**
- La ley presume un contrato si en los hechos hay subordinación, aunque exista boleta (Código del Trabajo, arts. 7 y 8).
- El dictamen 594/37 del 1-12-2026 reinterpretó la ley de plataformas digitales. No aclara si alcanza a trabajos profesionales a distancia.
- Para guardar dinero de terceros conviene usar un proveedor de pagos autorizado. No lo hemos investigado.

## 8. Riesgos

| Riesgo | Probabilidad | Impacto | Qué hacer |
|---|---|---|---|
| La pyme no paga | Alta | Alto | Preguntar precio hoy. Alternativa: primera misión financiada por una institución |
| No hay suficientes guías | Media | Alto | Formarlos desde adentro (ver sección 10) y partir con unos 4 externos |
| No hay profesionales que firmen | Alta | Alto | Acuerdos con instituciones de educación. Formar guías no resuelve este punto |
| Se usa como trabajo barato | Media | Alto | Pago mínimo, alcance cerrado y evaluación a la pyme |
| Error legal o tributario | Media | Alto | Revisión profesional obligatoria y límites claros |
| El CV comprobable no pesa al contratar | Media | Alto | Mostrar hoy la vista «Recibí un CV» a alguien que contrate y validar las equivalencias |
| "Esto ya existe" | Alta | Medio | Mostrar cómo se divide el problema y explicar la diferencia con JobPlace |
| Las cuentas se leen como promesa | Media | Alto | Mostrar siempre el caso en que se pierde lo pagado |
| Una boleta esconde un empleo | Media | Alto | Pregunta por el horario antes de publicar y revisión laboral |
| Se filtra información de la pyme | Media | Alto | Acuerdo, datos mínimos y sin nombres de clientes |

## 9. Validación rápida

| Preguntar a | Pregunta | Señal para seguir |
|---|---|---|
| 3 dueños de pymes | ¿Cuánto pagarías por resolver tu último problema administrativo con un equipo joven supervisado? | 2 de 3 dan un monto |
| 2 profesionales | ¿Revisarías y firmarías un trabajo por $7.000? | 1 de 2 acepta |
| 2 personas que contratan | ¿Este CV con comprobantes te haría llamar a alguien sin experiencia formal? | 1 de 2 dice que sí |

Son muy pocas respuestas para probar el modelo, pero sirven para detectar un problema grave y para contar en el pitch qué aprendieron.

## 10. Viabilidad de la gamificación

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
- **Punto débil:** con pedidos de $60.000 a $80.000, la guía y el profesional reciben entre $6.000 y $8.000 cada uno por trabajo. Es probable que no alcance. Opciones: subir el precio, agrupar pedidos o que una institución aporte esas horas.

Son supuestos, no predicciones. Se pueden cambiar en el menú Demo, "¿Se sostiene el modelo?". Las fuentes [13] a [29] están en [conceptualizacion_e_historias.md](conceptualizacion_e_historias.md).
