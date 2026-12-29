"""Lectura de los archivos ARFF nominales que usa el punto extra."""

from pathlib import Path

DATOS = Path(__file__).resolve().parent.parent / "datos"


def leer_arff(ruta):
    """Devuelve los atributos con sus valores posibles y la lista de instancias."""
    atributos = {}
    instancias = []
    en_datos = False
    for linea in Path(ruta).read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("%"):
            continue
        if en_datos:
            valores = [v.strip() for v in linea.split(",")]
            instancias.append(dict(zip(atributos, valores)))
        elif linea.lower().startswith("@attribute"):
            nombre, valores = linea.split(None, 1)[1].split("{", 1)
            atributos[nombre.strip()] = [v.strip() for v in valores.rstrip("} ").split(",")]
        elif linea.lower().startswith("@data"):
            en_datos = True
    return atributos, instancias
