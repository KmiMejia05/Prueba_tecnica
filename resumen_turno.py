"""Resumen de turno: lee los anexos A (log), B (tablero) y C (colas) y los resume.
Solo biblioteca estandar. Uso: python resumen_turno.py [carpeta_anexos] [archivo_salida]"""
import csv
import re
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

COLOMBIA = timezone(timedelta(hours=-5))
NIVELES = ["DEBUG", "INFO", "WARN", "ERROR", "FATAL"]
UMBRAL_DURACION = 0.50   # sube mas de 50 %
UMBRAL_DLQ = 100         # mas de 100 mensajes


# ---------- Anexo A: log ----------
def lineas_de_log(texto):
    """Devuelve (hora_utc, nivel, linea) por cada linea con formato de log."""
    salida = []
    for linea in texto.splitlines():
        m = re.match(r"(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d) UTC (DEBUG|INFO|WARN|ERROR|FATAL)\s", linea)
        if m:
            hora = datetime.strptime(m[1], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
            salida.append((hora, m[2], linea))
    return salida


def contar_niveles(texto):
    cuenta = Counter(nivel for _, nivel, _ in lineas_de_log(texto))
    return {n: cuenta.get(n, 0) for n in NIVELES}


def lineas_omitidas(texto):
    """El extracto resume lineas repetidas con '[... N lineas identicas ...]'."""
    return sum(int(n) for n in re.findall(r"\[\.\.\. (\d+) l.neas identicas", texto))


def primer_error(texto):
    for hora, nivel, linea in lineas_de_log(texto):
        if nivel == "ERROR":
            return hora, hora.astimezone(COLOMBIA), linea
    return None


def enmascarar(linea):
    linea = re.sub(r"paciente_id=\S+", "paciente_id=[ENMASCARADO]", linea)
    linea = re.sub(r'nombre=(?:"[^"]*"|\S+)', "nombre=[ENMASCARADO]", linea)
    linea = re.sub(r"dx=.*?(?= valor=|$)", "dx=[ENMASCARADO]", linea)
    return linea


def lineas_con_pacientes(texto):
    """Lineas con datos de paciente, ya enmascaradas."""
    return [enmascarar(l) for l in texto.splitlines()
            if re.search(r"paciente_id=|nombre=|dx=", l)]


# ---------- Anexo B: tablero ----------
def leer_tablero(texto):
    return list(csv.DictReader(texto.splitlines()))


def dias_con_ejecucion_esperada(filas):
    """Agrupa por bot los dias en que se esperaba al menos una ejecucion."""
    por_bot = {}
    for f in filas:
        if int(f["ejecuciones_esperadas"]) > 0:
            por_bot.setdefault(f["bot"], []).append(f)
    for dias in por_bot.values():
        dias.sort(key=lambda f: f["fecha"])
    return por_bot


def bots_con_duracion_en_alza(filas, umbral=UMBRAL_DURACION):
    """Bots cuyo ultimo dia supera en mas de `umbral` el promedio de sus 3 primeros dias."""
    resultado = []
    for bot, dias in dias_con_ejecucion_esperada(filas).items():
        if len(dias) < 4:
            continue
        base = sum(int(d["duracion_promedio_min"]) for d in dias[:3]) / 3
        ultimo = int(dias[-1]["duracion_promedio_min"])
        if base > 0 and ultimo > base * (1 + umbral):
            resultado.append((bot, round(base, 1), ultimo, round((ultimo / base - 1) * 100)))
    return resultado


def dias_bajo_100(filas):
    resultado = []
    for bot, dias in dias_con_ejecucion_esperada(filas).items():
        for d in dias:
            esperadas, ok = int(d["ejecuciones_esperadas"]), int(d["ejecuciones_ok"])
            if ok < esperadas:
                resultado.append((bot, d["fecha"], ok, esperadas, round(ok / esperadas * 100)))
    return resultado


# ---------- Anexo C: colas ----------
def leer_colas(texto):
    colas = []
    for l in texto.splitlines():
        m = re.match(r"(q\.[\w.]+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(.+)$", l)
        if m:
            colas.append({"cola": m[1], "listos": int(m[2]), "consumidores": int(m[4]), "edad": m[5].strip()})
    return colas


def colas_sin_consumidor(colas):
    """Colas de trabajo (no DLQ) con mensajes esperando y 0 consumidores.
    Las DLQ no se cuentan aqui porque por diseno no tienen consumidores."""
    return [c for c in colas if c["listos"] > 0 and c["consumidores"] == 0
            and not c["cola"].endswith(".dlq")]


def dlq_grandes(colas, umbral=UMBRAL_DLQ):
    return [c for c in colas if c["cola"].endswith(".dlq") and c["listos"] > umbral]


# ---------- Resumen ----------
def armar_resumen(carpeta="anexos"):
    a = (Path(carpeta) / "anexo_a.log").read_text(encoding="utf-8")
    b = (Path(carpeta) / "anexo_b.csv").read_text(encoding="utf-8")
    c = (Path(carpeta) / "anexo_c.txt").read_text(encoding="utf-8")
    filas, colas = leer_tablero(b), leer_colas(c)
    s = ["RESUMEN DE TURNO", "", "1. ANEXO A - lineas por nivel"]
    s += [f"   {n}: {k}" for n, k in contar_niveles(a).items()]
    s.append(f"   (el extracto omite {lineas_omitidas(a)} lineas ERROR identicas; no estan en la cuenta)")
    e = primer_error(a)
    if e:
        s.append(f"   Primer ERROR: {e[0]:%Y-%m-%d %H:%M:%S} UTC = {e[1]:%Y-%m-%d %H:%M:%S} hora Colombia (UTC-5)")
    s += ["", "2. ANEXO A - lineas con datos de paciente (enmascaradas)"]
    s += [f"   {l}" for l in lineas_con_pacientes(a)]
    s += ["", f"3. ANEXO B - duracion del ultimo dia > {UMBRAL_DURACION:.0%} sobre el promedio de los 3 primeros dias"]
    s += [f"   {bot}: {base} min -> {ult} min (+{pct}%)" for bot, base, ult, pct in bots_con_duracion_en_alza(filas)]
    s += ["", "4. ANEXO B - dias con exito < 100 % (sin dias sin ejecucion esperada)"]
    s += [f"   {bot} {f}: {ok}/{esp} ({pct}%)" for bot, f, ok, esp, pct in dias_bajo_100(filas)]
    s += ["", "5. ANEXO C - colas con mensajes y sin consumidores (sin contar DLQ)"]
    s += [f"   {q['cola']}: {q['listos']} mensajes, mas antiguo {q['edad']}" for q in colas_sin_consumidor(colas)]
    s.append(f"   DLQ con mas de {UMBRAL_DLQ} mensajes")
    s += [f"   {q['cola']}: {q['listos']} mensajes, mas antiguo {q['edad']}" for q in dlq_grandes(colas)]
    return "\n".join(s)


if __name__ == "__main__":
    carpeta = sys.argv[1] if len(sys.argv) > 1 else "anexos"
    resumen = armar_resumen(carpeta)
    print(resumen)
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(resumen + "\n", encoding="utf-8")
