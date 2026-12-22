# PARTE 2 · TRIAGE Y DECISIÓN
Lunes 19-oct-2026, 07:30 Colombia (12:30 UTC). Hora Colombia = UTC-5.

## 1. Tabla de prioridades

**Supuesto:** el Anexo C (parte 5) dice que el nivel de servicio fija la prioridad por defecto, pero no da la equivalencia. Asumo Elite = P1, Critical = P1 o P2 según el impacto y Standard = P3, y lo ajusto por impacto y plazo. Lo confirmaría con mi líder.

| Orden de atención | Hallazgo | Nivel | Prioridad | Justificación |
|---|---|---|---|---|
| 1 | `bot_radicacion_eps` caído desde el 17-oct (1030 de 1842 sin radicar, 0 consumidores) | Elite, Cliente A | **P1** | Caída total, un cliente que ya escribió y cierre de facturación el miércoles 21 |
| 2 | DLQ de facturación electrónica: 3200 mensajes `BUSINESS_RULE_INVALID_NIT` (Cliente B) | Critical | **P2** | Crece desde el 15-oct (último mensaje 19-oct 11:58 UTC) y no se arregla con reintentos. Sube a P1 si Cliente B confirma un cierre cercano |
| 3 | `bot_autorizaciones`: promedio de 22 a 41 min (38, 41 y 44 desde el 17) | Elite, Cliente A | **P2** | Sigue en 100 %, pero se alarga cada día y puede compartir causa con el punto 1. Sube a P1 con el primer error |
| 4 | Log DEBUG con nombre, documento y diagnóstico de pacientes en claro | Transversal | **P2** | No detiene nada, pero es una exposición de datos que sigue ocurriendo. Se contiene con un ticket el mismo día |
| 5 | `bot_informes_internos`: plantilla `resumen_v2` no encontrada (18 en DLQ, 5 días) | Standard, DSI interno | **P3** | Es interno y no afecta a clientes |

## 2. Plan de las primeras dos horas (07:30 a 09:30 hora Colombia)

| Hora | Qué hago | Escalo a |
|---|---|---|
| 07:30 – 07:45 | Abro el incidente P1 con horas en UTC y en Colombia. Abro ticket con los datos del Anexo A | RPA Developer (ticket) y líder técnico (aviso) |
| 07:45 – 07:50 | Reviso en solo lectura: colas (consumidores y edad de los mensajes), si el bot corre ahora, memoria del host y si rpa-prod-db responde a otros bots | |
| 07:50 | Envío el mensaje 3a: ampliar memoria de `ec2-prod-rpa-03`, estado de la base entre 02:31 y 03:02 UTC del 17-oct y qué otros bots usan ese host | Dirección de Operaciones de Producto |
| 08:00 | Respondo a la coordinadora (mensaje 3b) | |
| 08:00 – 09:00 | Concilio lo radicado contra el portal (el log da 812 y la última confirmada es FE-89013) y preparo el listado de pendientes sin datos de pacientes. Abro tickets: datos en el log (P2), DLQ de Cliente B (consulta a Cliente B y al RPA Developer) e informes internos (P3) | |
| 09:00 | Si no hay hora confirmada para la ampliación de memoria, escalo | Líder técnico |
| 09:30 | Si sigue sin respuesta, escalo. Actualizo a la coordinadora, haya o no novedad | Dirección de operaciones |
| Con la memoria ampliada | Relanzo bajo supervisión, mirando memoria y ritmo, y verifico cada tramo contra el portal | |

## 3. Qué NO voy a hacer
- **Modificar código en producción:** no es mi rol; va por ticket al RPA Developer.
- **Reiniciar o escalar EC2, broker o base de datos por mi cuenta:** se coordina con la Dirección de Operaciones de Producto.
- **Relanzar el bot de radicación sin conciliar:** puedo duplicar radicaciones, porque la cuenta de 812 puede estar desactualizada.
- **Reencolar o purgar la DLQ de Cliente B:** el error es de regla de negocio, así que reintentar fallaría y purgar borra la evidencia.
- **Prometer una hora de solución al cliente** sin confirmación de infraestructura.
- **Afirmar que la causa está probada:** el OOM sí; por qué creció la memoria, no.
- **Compartir logs con datos de pacientes**, ni con el cliente ni con una IA.

## 4. La llamada que nadie contesta
Son las 3 de la mañana. El bot Elite sigue caído, el workaround del runbook no lo resuelve y ya escalaste al desarrollador, al líder técnico y a la dirección de operaciones. Llevas 40 minutos sin que nadie conteste. El cierre de facturación del cliente es en dos días.

**¿Qué harías?**

Insistiría con el mensaje y la alerta y, si pasan unos 20 minutos sin respuesta, cambiaría de canal (una llamada) y subiría a la siguiente persona de la cadena de escalamiento, hasta tener la respuesta de un líder superior. Mientras espero, haría solo lo que está dentro de mi rol: dejar listo el listado de pendientes conciliado y el plan de reproceso, para ejecutarlo en cuanto alguien lo autorice, y mantener informado al cliente con el estado real, sin prometer una hora de solución. A medida que se acerque el cierre del cliente, aumentaría la frecuencia y el nivel de escalamiento.

**¿Qué no harías bajo ninguna circunstancia?**

No cambiaría el bot ni tocaría el código en producción, ni reiniciaría o escalaría EC2, el broker o la base de datos sin la autorización de la Dirección de Operaciones de Producto y de mis superiores. Tampoco tomaría decisiones que no estén aceptadas por la empresa, ni usaría permisos que no son de mi rol, ni reencolaría o purgaría la DLQ, ni le diría al cliente algo que no esté confirmado. Que nadie conteste no me da autorización para actuar por mi cuenta.

**¿Qué dejaría registrado?**

Todo el caso desde el inicio: el hallazgo, la prioridad, el orden de atención y la justificación demostrable, con las horas en UTC y en hora Colombia. También a quién llamé, por qué canal y a qué hora, qué decidí y qué no toqué, el estado del bot y de las colas en ese momento y lo que se le dijo al cliente, para dar contexto a mis superiores o al equipo que reciba el turno.
