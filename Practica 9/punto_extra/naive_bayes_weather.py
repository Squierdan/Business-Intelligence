"""Naive Bayes de weather.nominal calculado desde los conteos, como en Weka."""

import re

from arff import DATOS, leer_arff

DATASET = DATOS / "entrada" / "weather.nominal.arff"
PRUEBA = DATOS / "entrada" / "test.arff"
PREDICCION_WEKA = DATOS / "salida" / "extra_nb_weather_distribucion.txt"
CLASE = "play"


class NaiveBayes:
    def __init__(self, atributos, instancias, clase):
        self.atributos = {a: v for a, v in atributos.items() if a != clase}
        self.clases = atributos[clase]
        self.total = len(instancias)
        self.por_clase = {c: 0 for c in self.clases}
        self.conteos = {
            (a, v, c): 0 for a, valores in self.atributos.items() for v in valores for c in self.clases
        }
        for fila in instancias:
            c = fila[clase]
            self.por_clase[c] += 1
            for a in self.atributos:
                self.conteos[a, fila[a], c] += 1

    def a_priori(self, c):
        return (self.por_clase[c] + 1) / (self.total + len(self.clases))

    def condicional(self, atributo, valor, c):
        """P(valor | clase) sumando 1 a cada conteo, igual que Weka."""
        return (self.conteos[atributo, valor, c] + 1) / (
            self.por_clase[c] + len(self.atributos[atributo])
        )

    def predecir(self, dia):
        """Devuelve la clase con mayor probabilidad y la distribucion normalizada."""
        puntajes = {}
        for c in self.clases:
            p = self.a_priori(c)
            for a in self.atributos:
                p *= self.condicional(a, dia[a], c)
            puntajes[c] = p
        suma = sum(puntajes.values())
        distribucion = {c: p / suma for c, p in puntajes.items()}
        return max(distribucion, key=distribucion.get), distribucion


def entrenar():
    atributos, instancias = leer_arff(DATASET)
    return NaiveBayes(atributos, instancias, CLASE)


def leer_prediccion_weka(ruta=PREDICCION_WEKA):
    """Devuelve la clase y las probabilidades (yes, no) que dio Weka."""
    texto = ruta.read_text(encoding="utf-8")
    m = re.search(r"1:\?\s+\d+:(\S+)\s+\*?([\d.]+),\*?([\d.]+)", texto)
    if not m:
        raise ValueError(f"No se encontro la prediccion en {ruta.name}")
    return m.group(1), float(m.group(2)), float(m.group(3))


def main():
    modelo = entrenar()
    dia = leer_arff(PRUEBA)[1][0]
    clase, distribucion = modelo.predecir(dia)
    clase_weka, yes_weka, no_weka = leer_prediccion_weka()

    print("Instancia:", ", ".join(f"{a}={dia[a]}" for a in modelo.atributos))
    for c in modelo.clases:
        print(f"\nClase {c}: a priori {modelo.a_priori(c):.4f}")
        for a in modelo.atributos:
            print(f"  P({a}={dia[a]} | {c}) = {modelo.condicional(a, dia[a], c):.4f}")
    print(f"\nPython: {clase}  yes={distribucion['yes']:.6f}  no={distribucion['no']:.6f}")
    print(f"Weka:   {clase_weka}  yes={yes_weka:.6f}  no={no_weka:.6f}")
    iguales = (
        clase == clase_weka
        and abs(distribucion["yes"] - yes_weka) < 1e-6
        and abs(distribucion["no"] - no_weka) < 1e-6
    )
    print("Coincide con Weka:", "si" if iguales else "no")


if __name__ == "__main__":
    main()
