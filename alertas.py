"""Reglas de alerta sobre el tablero de ejecuciones (Anexo B).
Uso: python alertas.py [carpeta_anexos]   (hace un 'backtest' con los datos del tablero)"""
import sys
from pathlib import Path

from resumen_turno import dias_con_ejecucion_esperada, leer_tablero

# Prioridad por nivel de servicio (supuesto de TRIAGE.md)
PRIORIDAD = {"Elite": "P1", "Critical": "P2", "Standard": "P3", "Standby": "P3"}


def fallo(dia):
    return int(dia["ejecuciones_ok"]) < int(dia["ejecuciones_esperadas"])


def alertas_del_tablero(filas):
    """Regla 1: Elite o Critical -> alerta al primer fallo.
    Regla 2: Standard o Standby -> alerta con 2 fallos en los ultimos 3 dias.
    Los dias sin ejecucion esperada no cuentan. Devuelve (fecha, bot, nivel, prioridad, motivo)."""
    resultado = []
    for bot, dias in dias_con_ejecucion_esperada(filas).items():
        for i, d in enumerate(dias):
            if not fallo(d):
                continue
            nivel = d["nivel_servicio"]
            if nivel in ("Elite", "Critical"):
                resultado.append((d["fecha"], bot, nivel, PRIORIDAD[nivel], "fallo en una ejecucion"))
            elif sum(fallo(x) for x in dias[max(0, i - 2): i + 1]) >= 2:
                resultado.append((d["fecha"], bot, nivel, PRIORIDAD[nivel], "2 fallos en 3 dias"))
    return sorted(resultado)


def primera_alerta_por_bot(alertas):
    primera = {}
    for a in alertas:
        primera.setdefault(a[1], a)
    return primera


def primer_fallo_por_bot(filas):
    return {bot: next(d["fecha"] for d in dias if fallo(d))
            for bot, dias in dias_con_ejecucion_esperada(filas).items() if any(fallo(d) for d in dias)}


if __name__ == "__main__":
    carpeta = sys.argv[1] if len(sys.argv) > 1 else "anexos"
    filas = leer_tablero((Path(carpeta) / "anexo_b.csv").read_text(encoding="utf-8"))
    primeros = primer_fallo_por_bot(filas)
    print("PRIMERA ALERTA POR BOT (backtest sobre el tablero)")
    for bot, (fecha, _, nivel, prio, motivo) in primera_alerta_por_bot(alertas_del_tablero(filas)).items():
        print(f"  {bot} ({nivel}, {prio}): primer fallo {primeros[bot]}, primera alerta {fecha} ({motivo})")
