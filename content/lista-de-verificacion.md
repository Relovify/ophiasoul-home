---
output: lista-de-verificacion.html
lang: es
title: Lista de verificación para tu proveedor de IA · Ophiasoul
layout: document
scope: ai-infrastructure/ophiasoul-offer
gate: document
alt: en/ai-vendor-checklist.html
---

== 01 · cover ==
# Cómo usa tu proveedor de IA los datos de tu empresa

! Quince preguntas para pedir por escrito antes de firmar o renovar.

^ Versión del 28 de noviembre de 2026

%% D-20261202-12: the same list as a printable PDF (tools/make_pdf.py builds it from this page).
^ [Descargar PDF](ophiasoul-lista-de-verificacion.pdf)

== 02 · note ==
Antes de firmar o renovar con cualquier proveedor de inteligencia artificial, pide estas respuestas por escrito, cada una con la cláusula del contrato o la página pública que la respalda.

Si una respuesta solo aparece en una presentación comercial y no en el contrato, trátala como si no existiera.

== 03 · note ==
legend: Bajo cada pregunta, lo mínimo aceptable de un buen proveedor.

== 04 · text · float ==
## Entrenamiento y uso de datos

### 1. ¿Usan nuestras entradas, archivos o resultados para entrenar o mejorar sus modelos? ¿Cuál es la configuración por defecto en el plan que vamos a contratar?

answer: «No, por defecto», con la cláusula que lo dice; cualquier excepción la activa solo un administrador de tu empresa, nunca el proveedor.

### 2. ¿Qué pasa con una conversación cuando un usuario envía retroalimentación (pulgar arriba o abajo, reporte de error), y en qué casos su personal puede leer nuestro contenido?

answer: Dice cuánto tiempo se guarda esa conversación y para qué se usa, permite que el administrador apague la retroalimentación y limita la revisión humana a supuestos escritos y acotados.

== 05 · text ==
## Retención y borrado

### 3. ¿Cuánto tiempo conservan por defecto entradas, resultados y archivos, y podemos acortar ese plazo, incluso a retención cero?

answer: Un plazo en días para cada tipo de dato, configurable por tu administrador, y las condiciones exactas de la opción de retención cero o mínima.

### 4. ¿Qué excepciones al borrado existen (obligación legal, contenido marcado por seguridad, respaldos) y por cuánto tiempo?

answer: Una lista cerrada de excepciones, cada una con su plazo máximo.

### 5. Al terminar el contrato, ¿cómo recuperamos nuestros datos, en qué plazo los borran y qué constancia recibimos?

answer: Exportación en un formato utilizable, borrado en un plazo definido después de la exportación y confirmación por escrito.

== 06 · text ==
## Ubicación y transferencias

### 6. ¿En qué países se almacenan y en cuáles se procesan nuestros datos? ¿Podemos fijar la región, y qué pasa en picos de demanda?

answer: Distingue almacenamiento de procesamiento, nombra países, dice qué plan permite fijar la región y aclara si el procesamiento puede moverse a otra región cuando falta capacidad.

### 7. ¿Con qué instrumento contractual cubren el envío de nuestros datos fuera de México?

answer: Un contrato o adenda de tratamiento de datos que puedes leer completo antes de firmar, y que se mantiene al cambiar de plan.

== 07 · text · float ==
## Subencargados

### 8. ¿Qué terceros tratan nuestros datos, incluidos otros proveedores de modelos de IA, y alguno viene activado por defecto?

answer: Una lista pública de subencargados con país y función, y un control del administrador para apagar cualquier modelo de terceros antes de que alguien lo use.

### 9. ¿Cómo nos avisan de un subencargado nuevo y qué podemos hacer si no estamos de acuerdo?

answer: Aviso previo con un plazo definido, un canal al que tu equipo se puede suscribir y el derecho a objetar o terminar.

== 08 · text ==
## Controles, registros y auditoría

### 10. ¿Qué controla nuestro administrador: inicio de sesión único, alta y baja automática de usuarios, qué funciones y qué fuentes de datos puede usar cada grupo?

answer: Inicio de sesión único, aprovisionamiento automático, control por grupo y la garantía de que cada usuario solo ve lo que ya tenía permiso de ver en tus sistemas.

### 11. ¿Existen registros de auditoría del uso y de los cambios de configuración? ¿Qué incluyen, cuánto tiempo cubren y cómo se exportan?

answer: Registros exportables o disponibles por API, con usuario, acción y fecha, el periodo cubierto por escrito, y una aclaración de si incluyen o no el contenido de las conversaciones.

== 09 · text ==
## Propiedad de entradas y resultados

### 12. ¿Quién es dueño de lo que enviamos y de lo que el sistema genera? ¿Nos defienden si un resultado infringe derechos de un tercero?

answer: Conservas tus entradas y eres dueño de los resultados, el proveedor no reclama titularidad sobre tu información y existe un compromiso de defensa con condiciones claras.

== 10 · text · long=allowed ==
## Obligaciones bajo la ley mexicana de datos personales

### 13. ¿El contrato los coloca como encargado que trata datos personales solo por nuestras instrucciones, con confidencialidad, medidas de seguridad, borrado al terminar y subcontratación solo con nuestra autorización?

answer: Sí, con cláusulas que permiten acreditarlo; es lo que la Ley Federal de Protección de Datos Personales en Posesión de los Particulares (DOF 20-03-2025) y su Reglamento esperan de un encargado.

### 14. Si sufren una vulneración de seguridad que afecte nuestros datos, ¿en qué plazo y por qué medio nos avisan?

answer: Un plazo corto y definido en el contrato, para que tu empresa pueda informar de inmediato a las personas afectadas, como pide la ley.

### 15. Si van a usar la herramienta con datos de clientes o empleados, ¿qué cambia en nuestro aviso de privacidad, y la herramienta toma decisiones sobre personas sin intervención humana?

answer: Te dan la información que tu aviso de privacidad necesita (qué datos, para qué finalidades, quién los recibe) y te dicen si hay decisiones automatizadas, para que las personas puedan ejercer su derecho de oposición.

== 11 · close · id=agenda ==
## Siguiente paso

tab: Siguiente paso

Hablemos del proceso que más horas le cuesta a tu equipo.

%% The button goes to the booking address in content/_site.txt (`booking-url:`); until the calendar exists, the e-mail.
>> [Platiquemos](booking:)

^? El botón abre un correo a gtm@ophiasoul.ai. Te respondemos con opciones de horario.

== 12 · note · id=b11 ==
%% D-20261202-12: the legal note moved to /condiciones#lista; the footer's «Condiciones» link leads there (a note block holds two paragraphs).
%% D-20261202-12: the name on one line, the line «Entregamos sistemas que funcionan» on the next, never on the same line.
**Ophiasoul**

Entregamos sistemas que funcionan.

== 13 · footer ==
Ophiasoul · Oficinas Valle, S.A. de C.V.

[Aviso de privacidad](aviso-de-privacidad) [Condiciones](condiciones#lista) [Dirección de IA y diseño de sistemas](caio) [Calculadora de tiempo y valor](caio#calculator)

pill: reLovify
