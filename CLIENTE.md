# PARTE 3 · EL CLIENTE Y LA OPERACIÓN

## 3a. Escalamiento de las 7:50 · Dirección de Operaciones de Producto
Asunto: URGENTE (Elite) – necesito ventana HOY para ampliar la memoria de ec2-prod-rpa-03
Necesito que me confirmes por favor antes de las 09:00 (hora Colombia) una ventana y quién ejecuta el aumento de memoria de ec2-prod-rpa-03.
Urgente: bot_radicacion_eps (Cliente A, Elite) lleva 3 días sin completar, hay 1030 facturas sin radicar y el cliente cierra facturación el miércoles 21.
Causa: el kernel mató el proceso python3 por falta de memoria el 17-oct 02:31 UTC (16-oct 21:31 Colombia), con 99 % de 16 GB; luego hubo timeouts a rpa-prod-db hasta las 03:02 UTC.
También necesito: (a) estado de rpa-prod-db entre 02:31 y 03:02 UTC del 17-oct y (b) qué otros bots usan este host (bot_autorizaciones, también Elite, pasó de 22 a 44 min).
No relanzare el bot hasta tu confirmación y antes concilio lo radicado contra el portal para no duplicar.
Respóndeme por este medio; reviso a las 08:30.

## 3b. Respuesta de las 8:00 · Coordinadora de Facturación
Buenos días. Gracias por avisarnos, y lamento que no te escribiéramos antes.
El viernes 16, hacia las 9:30 p. m., el proceso de radicación se detuvo por falta de memoria en el servidor. Según nuestros registros alcanzó a radicar 812 de 1842 cuentas; las otras 1030 siguen pendientes, y el sábado, el domingo y hoy no se completó.
Ya pedimos a infraestructura ampliar la memoria. Al relanzar, verificamos contra el portal para no duplicar cuentas.
Todavía no puedo darte una hora de solución confiable porque depende de infraestructura, y prefiero no prometer algo que no pueda cumplir.
Te escribo a las 9:30 con novedades, haya o no avance.
Para planear el cierre del miércoles, ¿me confirmas hasta qué hora lo reciben y si hay cuentas que debamos priorizar?
Muchas gracias.
## 3c. Reporte de las 11:00 · Coordinadora de Facturación

> **Borrador de idea.** Cámbialo por lo que tú decidirías y borra esta nota antes del commit.

Hola. Te respondo tus dos preguntas y te cuento cómo vamos.
Con la memoria: infraestructura confirmó que hoy amplía la memoria del servidor, pero todavía no nos da una hora. Apenas la tengamos te escribo; hasta entonces no puedo prometerte ninguna.
Para el tema de radicar a mano, por ahora te pido que no. El proceso automático todavía tiene las 1030 cuentas en su cola y, al volver, podría radicar otra vez las que ustedes hagan a mano y duplicarlas, en estos momentos estoy cruzando lo radicado con el portal para darte el listado exacto de lo pendiente. Te lo envío antes de las 12:30 p. m. y con él decidimos juntos si se puede empezar a radicar a mano asi sea por las cuentas más urgentes, sin riesgo de duplicar.
Sobre el descuento no puedo darte una respuesta concreta, porque esa decisión no es mía, la toma el área comercial. Ya envié la consulta y te respondo antes de las 3:00 p. m., con su respuesta o con el estado en que esté.
Para armar ese listado me sirve saber hasta qué hora reciben el cierre del miércoles 21 y cuáles cuentas son las prioritarias, si me las puedes enviar.
Te comento a lsa 12:30 pm que novedad me entregan, muchas gracias.

**Tres líneas (fuera del límite):**
1. **Decidí yo solo:** pedir que no radiquen a mano todavía, por el riesgo de duplicar, y comprometerme con horas concretas (12:30 y 3:00 p. m.), sin prometer hora de memoria ni opinar sobre el descuento.
2. **Consulté antes:** al RPA Developer, si el bot omite lo que ya está radicado en el portal, y al área comercial para lo del descuento.
3. **Por qué:** una radicación duplicada es difícil de revertir y el descuento no es mi decisión; prefiero una respuesta más lenta pero cierta que una promesa que no pueda cumplir.
