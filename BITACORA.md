# BITÁCORA

## Herramienta y forma de uso
Usé **un chat de IA** (Claude, en un proyecto de claude.ai), no un agente con acceso al repositorio. Yo corrí todos los comandos de Git y de Python en mi equipo y yo hice todos los commits, así que no hay commits de agente ni archivo de instrucciones, los datos de los clientes los enmascare antes de enviarle la información a Claude.

## Qué le delegué y cómo lo dividí
- **Parte 1:** borrador de `DIAGNOSTICO.md`, que yo leí completo antes del commit.
- **Parte 4:** borrador del script (`resumen_turno.py`) y de las pruebas.
- **Partes 2 y 3:** borrador de `TRIAGE.md` y de los mensajes de `CLIENTE.md`. El punto 4 del triage lo escribí yo y le pedí que lo mejorara.
- **Parte 5:** se propuso la alerta de ejecuciones fallidas Claude creo el script(`alertas.py`) y sus pruebas posteriormente revisadas que si realizara las alertas adecuadas. 
- **Montaje del repositorio:** Los comandos los ejecuté yo.

## Cómo verifiqué cada entrega
- **Cifras y horas:** el código del diagnóstico y los scripts los ejecuté en mi equipo y comparé con el documento (conteos por nivel, primer ERROR 02:31:14 UTC = 21:31:14 en Colombia, 1842 − 812 = 1030).
- **Pruebas:** corrí `python -m unittest -v` hasta ver `OK` y volví a generar `SALIDA.txt` yo misma.
- **Antes de cada commit** revisé `git status` para confirmar que no apareciera `anexos/`.

## Qué me entregó mal y cómo me di cuenta
- **El primer código del diagnóstico no probaba la causa raíz.** Comparaba la hora del OOM con la del primer timeout y promediaba autorizaciones. Lo noté cuando pregunté si servía para verificar el agotamiento de memoria; entonces se agregó la prueba de la memoria.
- **El borrador decía que el log estaba "sanitizado, por verificar".** Al leer el enunciado completo, el Anexo A traía nombres, documentos y diagnósticos en claro; se corrigió.
- **La primera estructura de carpetas no incluía `.gitignore`.** Se corrigió después de leer el enunciado completo, antes de copiar los anexos.
- **Mensaje 3c:** el borrador decía que estaba cruzando datos con el portal, pero en mi triage planeaba hacerlo a las 8:00. Quedó señalado para decidir una sola versión.

## Qué decidí sin consultarle
- Las prioridades y los límites de mi triage, y mi respuesta al punto 4. 
- Qué subir al repositorio.
- Si radico o no a mano y qué decir del descuento en el mensaje 3c.

## Qué hice con los datos de pacientes antes de darle los anexos
- Mi primer archivo traía las líneas de pacientes como `[REDACTED]`. Antes de entregarlos a la ia se enmascaro con la función re que son expresiones regulares que hace parte de la biblioteca estandar de Python.

- Los anexos viven solo en mi equipo, en `anexos/`, y están en `.gitignore`. Los tres archivos se separaron en el entorno del chat, y yo los descargué.
- El script enmascara ID, nombre y diagnóstico, y una prueba comprueba que no aparezcan en la salida.

## Tres reglas
1. **Qué se le puede delegar a la IA:** borradores, scripts, pruebas y mensajes que se puedan verificar con los datos, siempre con datos enmascarados y diciéndole sus límites. **Nunca:** decisiones sobre producción (reiniciar, escalar, tocar código, purgar colas), datos de pacientes en claro ni promesas al cliente.
2. **Antes de dar un archivo a una IA, pregunta qué datos lleva.** Un agente que lee un archivo lo envía a un tercero. Se enmascara antes de entregarlo y los datos originales no van al repositorio.
3. **Antes de actuar sobre lo que te entregó:** recalcula las cifras con tu propio código, contrástalas con la fuente y separa lo comprobado de lo inferido. Si no puedes defenderlo sin la IA, no lo uses.
