"""Arbol J48 de loan_risk pasado a Python y comparado con Weka y scikit-learn."""

import re

from arff import DATOS, leer_arff

DATASET = DATOS / "entrada" / "loan_risk_dataset.arff"
SALIDA_WEKA = DATOS / "salida" / "a2_j48_loan_cv10.txt"
PREDICCIONES_WEKA = DATOS / "salida" / "extra_j48_loan_predicciones.txt"
CLASE = "Loan_Decision"


def predecir(edad, ingreso, historial):
    """Recorre el arbol de Weka y devuelve la clase y la regla que se cumplio."""
    if historial == "good":
        return "safe", "Loan_History = good"
    if historial == "poor":
        return "risky", "Loan_History = poor"
    if historial == "average":
        if ingreso == "low":
            return "risky", "Loan_History = average, Income = low"
        if ingreso in ("medium", "high"):
            regla = f"Loan_History = average, Income = {ingreso}, Age = {edad}"
            if edad == "young":
                return "risky", regla
            if edad in ("middle-aged", "senior"):
                return "safe", regla
    raise ValueError(f"Valores fuera del modelo: {edad}, {ingreso}, {historial}")


def leer_predicciones_weka(ruta=PREDICCIONES_WEKA):
    """Lee la columna predicted de la salida PlainText de Weka."""
    patron = re.compile(r"^\s*\d+\s+\d+:\S+\s+\d+:(\S+)")
    lineas = ruta.read_text(encoding="utf-8").splitlines()
    return [m.group(1) for m in map(patron.match, lineas) if m]


def coincidencias(a, b):
    if len(a) != len(b):
        raise ValueError(f"Cantidad distinta de predicciones: {len(a)} y {len(b)}")
    return sum(x == y for x, y in zip(a, b))


def predecir_sklearn(atributos, instancias):
    """Entrena un arbol con entropia y predice sobre el mismo dataset."""
    from sklearn.preprocessing import OneHotEncoder
    from sklearn.tree import DecisionTreeClassifier

    columnas = [a for a in atributos if a != CLASE]
    filas = [[fila[c] for c in columnas] for fila in instancias]
    codificador = OneHotEncoder(categories=[atributos[c] for c in columnas])
    x = codificador.fit_transform(filas)
    y = [fila[CLASE] for fila in instancias]
    arbol = DecisionTreeClassifier(criterion="entropy", random_state=1).fit(x, y)
    return list(arbol.predict(x)), arbol


def main():
    atributos, instancias = leer_arff(DATASET)
    reales = [fila[CLASE] for fila in instancias]
    propias = [predecir(f["Age"], f["Income"], f["Loan_History"])[0] for f in instancias]
    weka = leer_predicciones_weka()
    sklearn, arbol = predecir_sklearn(atributos, instancias)

    total = len(instancias)
    print(f"Instancias: {total}")
    for nombre, a, b in (
        ("Python (if/else) y Weka", propias, weka),
        ("scikit-learn y Weka", sklearn, weka),
        ("Python (if/else) y clase real", propias, reales),
        ("scikit-learn y clase real", sklearn, reales),
    ):
        n = coincidencias(a, b)
        print(f"{nombre}: {n}/{total} = {100 * n / total:.2f} %")
    hojas = re.search(r"Number of Leaves\s*:\s*(\d+)", SALIDA_WEKA.read_text(encoding="utf-8")).group(1)
    print(f"Hojas en J48: {hojas}")
    print(f"Hojas en scikit-learn: {arbol.get_n_leaves()}")


if __name__ == "__main__":
    main()
