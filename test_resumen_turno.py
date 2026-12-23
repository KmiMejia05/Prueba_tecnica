import re
import unittest
from pathlib import Path

import resumen_turno as r

LOG = (
    "2026-10-17 02:31:14 UTC ERROR [kernel] Out of memory\n"
    "2026-10-17 02:31:15 UTC INFO  [supervisor] Worker caido\n"
    "2026-10-17 02:31:22 UTC ERROR [worker-1] timeout\n"
    "[... 5 lineas identicas de timeout ...]\n"
)


class PruebasResumen(unittest.TestCase):
    def test_enmascara_nombre_documento_y_diagnostico(self):
        # Datos inventados para la prueba (no son los de los anexos)
        linea = ('2026-10-17 02:09:31 UTC DEBUG [worker-1] payload=FE-1 paciente_id=9999000111 '
                 'nombre="Persona Ficticia Uno" dx=Diagnostico de prueba, largo valor=100')
        salida = r.lineas_con_pacientes(linea)[0]
        for dato in ("9999000111", "Persona", "Ficticia", "Diagnostico", "largo"):
            self.assertNotIn(dato, salida)
        self.assertIn("FE-1", salida)
        self.assertIn("valor=100", salida)

    def test_resumen_real_no_muestra_datos_de_pacientes(self):
        ruta = Path("anexos/anexo_a.log")
        if not ruta.exists():
            self.skipTest("no estan los anexos")
        texto = ruta.read_text(encoding="utf-8")
        sensibles = []
        for l in texto.splitlines():
            if "paciente_id=" in l:
                sensibles += re.findall(r"paciente_id=(\S+)", l)
                sensibles += re.findall(r'nombre="([^"]*)"', l)
                sensibles += re.findall(r"dx=(.*?) valor=", l)
        sensibles = [s for s in sensibles if s and "REDACTED" not in s]
        self.assertTrue(sensibles, "no se encontraron datos de paciente para comprobar")
        resumen = r.armar_resumen("anexos")
        for s in sensibles:
            self.assertNotIn(s, resumen)

    def test_cuenta_niveles_y_omitidas(self):
        n = r.contar_niveles(LOG)
        self.assertEqual((n["ERROR"], n["INFO"], n["FATAL"]), (2, 1, 0))
        self.assertEqual(r.lineas_omitidas(LOG), 5)

    def test_primer_error_en_utc_y_colombia(self):
        utc, col, _ = r.primer_error(LOG)
        self.assertEqual(utc.strftime("%d %H:%M:%S"), "17 02:31:14")
        self.assertEqual(col.strftime("%d %H:%M:%S"), "16 21:31:14")

    def test_duracion_en_alza_marca_solo_al_que_sube(self):
        def fila(bot, dia, dur):
            return {"bot": bot, "fecha": f"2026-10-{dia}", "ejecuciones_esperadas": "1",
                    "ejecuciones_ok": "1", "duracion_promedio_min": str(dur)}
        filas = [fila("sube", d, v) for d, v in zip((13, 14, 15, 16), (10, 10, 10, 16))]
        filas += [fila("estable", d, v) for d, v in zip((13, 14, 15, 16), (10, 10, 10, 15))]
        self.assertEqual([x[0] for x in r.bots_con_duracion_en_alza(filas)], ["sube"])

    def test_dias_bajo_100_ignora_dias_sin_ejecucion_esperada(self):
        filas = [
            {"bot": "k", "fecha": "2026-10-17", "ejecuciones_esperadas": "0", "ejecuciones_ok": "0"},
            {"bot": "k", "fecha": "2026-10-19", "ejecuciones_esperadas": "12", "ejecuciones_ok": "11"},
        ]
        self.assertEqual(r.dias_bajo_100(filas), [("k", "2026-10-19", 11, 12, 92)])

    def test_colas(self):
        texto = ("q.trabajo       10   0   0   1 hora\n"
                 "q.sana           0   0   1   -\n"
                 "q.vieja.dlq     500   0   0   2 dias\n"
                 "q.chica.dlq      50   0   0   1 dia\n")
        colas = r.leer_colas(texto)
        self.assertEqual([c["cola"] for c in r.colas_sin_consumidor(colas)], ["q.trabajo"])
        self.assertEqual([c["cola"] for c in r.dlq_grandes(colas)], ["q.vieja.dlq"])


if __name__ == "__main__":
    unittest.main()
