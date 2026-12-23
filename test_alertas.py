import unittest
from pathlib import Path

import alertas as a
from resumen_turno import leer_tablero


def fila(bot, nivel, fecha, esperadas, ok):
    return {"bot": bot, "nivel_servicio": nivel, "fecha": f"2026-10-{fecha}",
            "ejecuciones_esperadas": str(esperadas), "ejecuciones_ok": str(ok)}


class PruebasAlertas(unittest.TestCase):
    def test_elite_alerta_al_primer_fallo(self):
        filas = [fila("e", "Elite", 13, 1, 1), fila("e", "Elite", 14, 1, 0)]
        self.assertEqual(a.alertas_del_tablero(filas)[0][:4], ("2026-10-14", "e", "Elite", "P1"))

    def test_standard_necesita_dos_fallos_en_tres_dias(self):
        uno = [fila("s", "Standard", 13, 1, 1), fila("s", "Standard", 14, 1, 0)]
        dos = uno + [fila("s", "Standard", 15, 1, 1), fila("s", "Standard", 16, 1, 0)]
        self.assertEqual(a.alertas_del_tablero(uno), [])
        self.assertEqual([x[0] for x in a.alertas_del_tablero(dos)], ["2026-10-16"])

    def test_dia_sin_ejecucion_esperada_no_alerta(self):
        filas = [fila("k", "Elite", 17, 0, 0), fila("k", "Elite", 18, 1, 1)]
        self.assertEqual(a.alertas_del_tablero(filas), [])

    def test_con_datos_reales_radicacion_alerta_el_17(self):
        ruta = Path("anexos/anexo_b.csv")
        if not ruta.exists():
            self.skipTest("no estan los anexos")
        filas = leer_tablero(ruta.read_text(encoding="utf-8"))
        primera = a.primera_alerta_por_bot(a.alertas_del_tablero(filas))
        self.assertEqual(primera["bot_radicacion_eps"][0], "2026-10-17")
        self.assertNotIn("bot_autorizaciones", primera)
        self.assertNotIn("bot_kardex_medicamentos", primera)


if __name__ == "__main__":
    unittest.main()
