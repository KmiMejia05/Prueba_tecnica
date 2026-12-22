# PARTE 1 · DIAGNÓSTICO
Corte: lunes 19-oct-2026, 07:30 Colombia (12:30 UTC). COL = UTC-5.

## 1. ¿Qué pasó?

`bot_radicacion_eps` (Cliente A, Elite) se quedó sin memoria en `ec2-prod-rpa-03` y terminó en FAILED con 812 de 1842 facturas reportadas como radicadas (44,1 %). Quedan 1030 en cola, sin consumidores.

| UTC | Colombia | Evento |
|---|---|---|
| 17-oct 01:50:02 | 16-oct 20:50:02 | Inicia run 8841 (lote de 1842 a las 01:50:11 UTC) |
| 17-oct 02:14:08 | 16-oct 21:14:08 | Memoria al 91 % (14,6 de 16 GB) |
| 17-oct 02:22:40 | 16-oct 21:22:40 | Memoria al 96 % |
| 17-oct 02:24:17 | 16-oct 21:24:17 | Portal EPS responde en 8,4 s (p50 habitual 1,2 s) |
| 17-oct 02:26:03 | 16-oct 21:26:03 | Último avance reportado: 812 facturas, 11/min |
| 17-oct 02:29:58 | 16-oct 21:29:58 | Memoria al 99 % |
| 17-oct 02:31:14 | 16-oct 21:31:14 | OOM: el kernel mata `python3`. Última confirmada: FE-89013 |
| 17-oct 02:31:15 | 16-oct 21:31:15 | Primer reinicio (1 de 5) |
| 17-oct 02:31:22 | 16-oct 21:31:22 | Primer timeout a `rpa-prod-db` |
| 17-oct 03:02:49 | 16-oct 22:02:49 | Máximo de reintentos; run detenido (FAILED a las 03:02:50 UTC) |
| 18 y 19-oct | Hora no disponible | Mismo patrón según la nota del log; ninguna ejecución completa |
| 19-oct 12:15 | 19-oct 07:15 | Correo de Cliente A; cierre de facturación el miércoles 21 |
| 19-oct 12:20 | 19-oct 07:20 | Corte de colas: 1030 mensajes, 0 consumidores |

Entre el FAILED y el correo pasaron 2 días, 9 h y 12 min. Los anexos no muestran ninguna alerta atendida en ese lapso.

## 2. Causa raíz

**Agotamiento de la memoria del host por el proceso `python3` del bot durante el lote**, que terminó en OOM kill (`anon-rss` de 15.502.112 kB en un host de 16 GB).

Lo que **no** está demostrado es por qué creció la memoria (fuga, carga completa del lote, cambio de código o de configuración). Los anexos no registran ningún cambio de memoria ni su hora. Se necesita: log completo y métricas de memoria (RPA Developer) e historial de cambios de la instancia (Dirección de Operaciones de Producto).

Por qué lo demás es consecuencia o síntoma:

- **Timeouts de BD:** en el extracto aparecen después del OOM. Ver la reserva en el punto 5.
- **Portal EPS lento:** se registra con la memoria ya en 96 %. Es compatible con un host saturado, pero no se puede descartar lentitud propia del portal.
- **Caída del ritmo:** acompaña la degradación; es un síntoma.
- **5 reinicios y FAILED:** reacción del supervisor. Reiniciar no resolvió la falla.
- **1030 en cola y correo del cliente:** impacto. 1842 − 812 = 1030, igual a la cola.

## 3. Mismo incidente vs. independientes

| Grupo | Hallazgos | Justificación |
|---|---|---|
| **Incidente A** (Elite, Cliente A) | OOM, portal lento, timeouts de BD, FAILED del 17 al 19, `q.radicacion.eps`, correo | Mismo bot y cadena temporal; la cifra de pendientes cuadra |
| **Posible relación con A, sin confirmar** | `bot_autorizaciones` más lento | Empieza el 17 y es del mismo cliente, pero no sabemos en qué host corre ni qué recursos comparte |
| **Independiente B** (Critical, Cliente B) | 3200 mensajes en `q.facturacion.electronica.dlq` por `BUSINESS_RULE_INVALID_NIT` | Primer mensaje el 15-oct 10:04 UTC (05:04 COL), 1 día y 16 h antes del OOM; otro bot, cliente y error |
| **Independiente C** (Standard, DSI) | `bot_informes_internos`: plantilla `resumen_v2` no encontrada | Falla desde el 14-oct (también 16 a 19); error de plantilla, anterior al incidente A |

Prioridad propuesta: A, luego B (sigue activo: último mensaje 19-oct 11:58 UTC, 06:58 COL) y después C.

## 4. Falsos problemas y problemas ocultos

**Parece un problema y no lo es (o no es lo que parece):**

- `bot_kardex_medicamentos` con 0 % el 17 y 18: era fin de semana y el bot corre de lunes a viernes. El 19 terminó bien y su cola está en 0.
- Cientos de timeouts de BD: parecen una caída de la base, pero en este extracto surgen tras el OOM.
- `q.facturacion.electronica` (cola principal): 14 listos, 1 sin confirmar, 3 min de antigüedad; no muestra atasco. El problema está en su DLQ.

**No lo parece y sí lo es:**

- **Facturación electrónica con 92 %:** oculta 3200 mensajes en DLQ. Reencolar sin corregir el NIT previsiblemente volvería a fallar.
- **`bot_autorizaciones` con 100 %:** la duración promedio pasó de 22 min (13 a 16) a 41 min (17 a 19), +86 %, y sigue subiendo (38, 41, 44). Hay 268 mensajes listos.
- **Cifra de 812:** se reporta a las 02:26:03 UTC y el proceso vivió hasta las 02:31:14 UTC. Puede haber facturas radicadas en el portal y no registradas. **Conciliar contra el portal antes de reprocesar**, para no duplicar.
- **Duración del run fallido (71 a 73 min):** igual a la de un run exitoso (promedio 71). Una alerta por duración no lo detecta.
- **Log DEBUG en producción:** escribe documento, nombre y diagnóstico de pacientes **en claro** (líneas de las 02:09:31 y 02:09:44 UTC; 16-oct 21:09 COL). No tumba el bot, pero expone datos sensibles. Requiere ticket al RPA Developer y aviso al responsable de protección de datos.

## 5. ¿Cómo lo comprobé?

| Hipótesis inicial | Prueba | Resultado |
|---|---|---|
| H0: el proceso del bot agotó la memoria del host | Seguir la memoria registrada y leer el evento del kernel | 91,2 % → 96,2 % → 99,4 %; OOM de `python3` (14,78 GiB) a las 02:31:14 UTC (16-oct 21:31:14 COL). **Se sostiene**; no explica por qué creció |
| H1: la caída de la BD originó la falla | Comparar la hora del OOM con la del primer timeout | OOM 02:31:14 UTC; primer timeout 02:31:22 UTC (8 s después). La memoria ya estaba en 91 % desde 02:14:08 UTC. **No se sostiene con el extracto** |
| H2: la DLQ de Cliente B es efecto del incidente A | Comparar primer mensaje, cliente y error | Empieza 1 día, 16 h y 27 min antes del OOM. **Rechazada** |
| H3: autorizaciones está sano porque tiene 100 % | Promediar `duracion_promedio_min` antes y desde el 17 | 22,0 → 41,0 min. **Rechazada**; causa sin determinar |

Código para reproducirlo (los anexos se esperan en la carpeta `anexos/`):

```python
import re
a = open('anexos/anexo_a.log', encoding='utf-8').read()
b = open('anexos/anexo_b.csv', encoding='utf-8').read().splitlines()

# H0: memoria del host y proceso eliminado
for h, gb, total in re.findall(r' ([\d:]{8}) UTC WARN .*memoria.*\(([\d.]+) GB / (\d+) GB', a):
    print(h, f'{float(gb) / int(total):.1%}')
h, pid, rss = re.search(r' ([\d:]{8}) UTC ERROR \[kernel\].*Killed process (\d+).*anon-rss:(\d+)kB', a).groups()
print(h, 'OOM pid', pid, f'{int(rss) / 1024**2:.2f} GiB')

# H1: primer OOM y primer timeout
for k in ('Out of memory', 'timed out'):
    print(k, re.search(r' ([\d:]{8}) UTC .*' + k, a)[1])

# H3: duración promedio de autorizaciones
f = [l.split(',') for l in b if l.startswith('bot_autorizaciones,')]
for ini, fin in (('2026-10-13', '2026-10-16'), ('2026-10-17', '2026-10-19')):
    x = [int(r[-1]) for r in f if ini <= r[4] <= fin]
    print(ini, fin, sum(x) / len(x))
```

**Reserva sobre H1:** el primer timeout declara 30.000 ms de espera, pero aparece 7 s después del reinicio. Ese intento habría empezado antes del OOM, o el log no registra bien los tiempos. Antes de cerrar H1 se necesita el log completo y las métricas de `rpa-prod-db` desde las 01:50 UTC.

## Datos faltantes e inconsistencias

| Pendiente | A quién preguntar |
|---|---|
| Logs del 18 y 19. La cola sigue exactamente en 1030: ¿esos runs no radicaron nada o entraron facturas nuevas? | RPA Developer |
| El mensaje más antiguo de `q.radicacion.eps` data de ~17-oct 03:20 UTC (16-oct 22:20 COL), posterior al inicio del lote. ¿Hubo republicación? | RPA Developer |
| El tablero indica horario 02:00 sin zona; el log dispara a las 01:50 UTC | RPA Developer |
| El "ritmo" del log no coincide con los avances: entre 02:18:52 y 02:26:03 UTC da 4,5/min, no 11/min | RPA Developer |
| "187 líneas" de timeout en unos 28 min son muchas para un solo worker con esperas de 30 s | RPA Developer |
| Bots que corren en `ec2-prod-rpa-03` y recursos compartidos con autorizaciones | Dirección de Operaciones de Producto |
| Hora límite del cierre del miércoles 21 y cuáles son las "cuentas de la semana pasada" | Coordinación de Facturación de Cliente A |
