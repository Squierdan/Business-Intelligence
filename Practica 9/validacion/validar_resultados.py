"""Vuelve a correr los modelos con weka.jar y compara con los buffers y el README."""

import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import unquote

BASE = Path(__file__).resolve().parent.parent
ENTRADA = BASE / "datos" / "entrada"
SALIDA = BASE / "datos" / "salida"
sys.path.insert(0, str(BASE / "punto_extra"))
sys.dont_write_bytecode = True

import j48_loan_risk
import naive_bayes_weather
from arff import leer_arff

RUTAS_WEKA = (
    "/usr/share/weka/weka.jar",
    "C:/Program Files/Weka-3-8-6/weka.jar",
    "/Applications/weka-3.8.6.app/Contents/app/weka.jar",
)
J48 = ["weka.classifiers.trees.J48", "-C", "0.25", "-M", "2"]
BAYES = ["weka.classifiers.bayes.NaiveBayes"]
SALIDA_TEXTO = "weka.classifiers.evaluation.output.prediction.PlainText"

errores = []
controles = 0


def comprobar(condicion, mensaje):
    global controles
    controles += 1
    if not condicion:
        errores.append(mensaje)


def leer(nombre):
    return (SALIDA / nombre).read_text(encoding="utf-8")


def evaluacion(texto):
    """Exactitud y matriz de confusion de la ultima evaluacion del texto."""
    exactitud = float(re.findall(r"^Correctly Classified Instances\s+\d+\s+([\d.]+)\s+%", texto, re.M)[-1])
    bloque = texto.rsplit("=== Confusion Matrix ===", 1)[1]
    matriz = [[int(n) for n in fila.split()] for fila in re.findall(r"^([\d ]+)\|", bloque, re.M)]
    return exactitud, matriz


def clusteres(texto):
    """SSE y tamanos de los clusteres."""
    sse = float(re.search(r"squared errors: ([\d.]+)", texto).group(1))
    bloque = texto.split("Clustered Instances", 1)[1].split("Class attribute", 1)[0]
    return sse, [int(n) for n in re.findall(r"^\d+\s+(\d+) \(", bloque, re.M)]


def clases_a_clusteres(texto):
    bloque = texto.split("Classes to Clusters:", 1)[1]
    matriz = [[int(n) for n in fila.split()] for fila in re.findall(r"^([\d ]+)\|", bloque, re.M)]
    mal = re.search(r"Incorrectly clustered instances :\s+([\d.]+)\s+([\d.]+)\s+%", bloque)
    return matriz, float(mal.group(1)), float(mal.group(2))


def buscar_weka():
    candidatos = [os.environ.get("WEKA_JAR"), *RUTAS_WEKA]
    jar = next((c for c in candidatos if c and Path(c).is_file()), None)
    return jar if jar and shutil.which("java") else None


def correr(jar, argumentos):
    r = subprocess.run(["java", "-cp", jar, *argumentos], capture_output=True, text=True, timeout=120)
    if r.returncode:
        raise RuntimeError(f"Weka fallo con {argumentos[0]}: {r.stderr.strip()[-300:]}")
    return r.stdout


def kmeans(k, *extra):
    return ["weka.clusterers.SimpleKMeans", "-V", "-N", str(k), "-I", "500", "-S", "10", *extra]


def validar_buffers():
    esperadas = {
        "a1_j48_iris_split66.txt": (96.0784, [[15, 0, 0], [0, 19, 0], [0, 2, 15]]),
        "a1_j48_iris_cv10.txt": (96.0, [[49, 1, 0], [0, 47, 3], [0, 2, 48]]),
        "a2_j48_loan_cv10.txt": (100.0, [[497, 0], [0, 503]]),
        "b1_nb_weather_training.txt": (92.8571, [[9, 0], [1, 4]]),
        "b1_nb_weather_cv10.txt": (57.1429, [[7, 2], [4, 1]]),
    }
    for nombre, valor in esperadas.items():
        comprobar(evaluacion(leer(nombre)) == valor, f"{nombre}: exactitud o matriz distinta")
    comprobar(re.search(r"1:\?\s+1:yes\s+0\.667", leer("b3_nb_weather_prediccion.txt")), "B3: prediccion distinta")
    comprobar(
        clases_a_clusteres(leer("c4_kmeans_iris_k3_classes.txt"))
        == ([[0, 50, 0], [47, 0, 3], [14, 0, 36]], 17.0, 11.3333),
        "C4: clases contra clusteres distintas",
    )


def validar_weka(jar):
    """Corre otra vez cada modelo y lo compara con lo guardado desde el Explorer."""
    iris, loan = str(ENTRADA / "iris.arff"), str(ENTRADA / "loan_risk_dataset.arff")
    weather, prueba = str(ENTRADA / "weather.nominal.arff"), str(ENTRADA / "test.arff")
    sin_clase = [
        "weka.clusterers.FilteredClusterer", "-t", iris, "-F", "weka.filters.unsupervised.attribute.Remove -R 5",
        "-W", "weka.clusterers.SimpleKMeans", "--",
    ]
    tareas = {
        "a1_j48_iris_split66.txt": [*J48, "-t", iris, "-split-percentage", "66"],
        "a1_j48_iris_cv10.txt": [*J48, "-t", iris, "-x", "10"],
        "a2_j48_loan_cv10.txt": [*J48, "-t", loan, "-x", "10"],
        "b1_nb_weather_training.txt": [*BAYES, "-t", weather, "-no-cv"],
        "b1_nb_weather_cv10.txt": [*BAYES, "-t", weather, "-x", "10"],
        "extra_j48_loan_predicciones.txt": [*J48, "-t", loan, "-T", loan, "-classifications", SALIDA_TEXTO],
        "extra_nb_weather_distribucion.txt": [
            *BAYES, "-t", weather, "-T", prueba, "-classifications", f"{SALIDA_TEXTO} -distribution -decimals 6",
        ],
        "c4_kmeans_iris_k3_classes.txt": [*kmeans(3), "-t", iris, "-c", "last"],
    }
    for k in range(2, 7):
        tareas[f"c1_kmeans_iris_k{k}.txt"] = [*sin_clase, *kmeans(k)[1:]]
    with ThreadPoolExecutor(max_workers=4) as grupo:
        textos = dict(zip(tareas, grupo.map(lambda a: correr(jar, a), tareas.values())))
    for nombre, texto in textos.items():
        if nombre.startswith("extra"):
            iguales = texto.split() == leer(nombre).split()
        elif nombre.startswith("c1"):
            iguales = clusteres(texto) == clusteres(leer(nombre))
        elif nombre.startswith("c4"):
            iguales = clases_a_clusteres(texto) == clases_a_clusteres(leer(nombre))
        else:
            iguales = evaluacion(texto) == evaluacion(leer(nombre))
        comprobar(iguales, f"{nombre}: Weka por consola no coincide con el buffer guardado")
    return len(textos)


def validar_python():
    _, instancias = leer_arff(j48_loan_risk.DATASET)
    propias = [j48_loan_risk.predecir(f["Age"], f["Income"], f["Loan_History"])[0] for f in instancias]
    n = j48_loan_risk.coincidencias(propias, j48_loan_risk.leer_predicciones_weka())
    comprobar(n == len(instancias) == 1000, f"J48 en Python coincide solo en {n}")
    combinaciones = {}
    for f in instancias:
        combinaciones.setdefault((f["Age"], f["Income"], f["Loan_History"]), set()).add(f["Loan_Decision"])
    comprobar(
        len(combinaciones) == 27 and all(len(c) == 1 for c in combinaciones.values()),
        "loan_risk: las combinaciones de atributos no son 27 o tienen mas de una clase",
    )
    dia = leer_arff(naive_bayes_weather.PRUEBA)[1][0]
    clase, p = naive_bayes_weather.entrenar().predecir(dia)
    clase_weka, si, no = naive_bayes_weather.leer_prediccion_weka()
    comprobar(
        clase == clase_weka and abs(p["yes"] - si) < 1e-6 and abs(p["no"] - no) < 1e-6,
        "Naive Bayes en Python no coincide con Weka",
    )
    return n


def validar_readme():
    texto = (BASE / "README.md").read_text(encoding="utf-8")
    filas = [
        "| Percentage split 66 % | 51 | 49 | 96.08 % | 0.9408 |",
        "| 10-fold cross-validation | 150 | 144 | 96.00 % | 0.9400 |",
        "| risky | 1.000 | 1.000 | 1.000 | 497 | 0 |",
        "| Use training set | 13 de 14 | 92.86 % | 0.8372 |",
        "| 10-fold cross-validation | 8 de 14 | 57.14 % | -0.0244 |",
        "| Iris-versicolor | 47 | 0 | 3 |",
        "| Iris-virginica | 14 | 0 | 36 |",
        "11.33 %",
        "0.667",
        "0.666644",
    ]
    anterior = None
    for k in range(2, 7):
        sse, tamanos = clusteres(leer(f"c1_kmeans_iris_k{k}.txt"))
        baja = "" if anterior is None else f"{100 * (anterior - sse) / anterior:.2f} %"
        filas.append(f"| {k} | {sse:.4f} | {baja or 'No aplica'} | {', '.join(map(str, tamanos))} |")
        anterior = sse
    for fila in filas:
        comprobar(fila in texto, f"README: no aparece {fila!r}")

    enlaces = [e for e in re.findall(r"\]\(([^)#]+)\)", texto) if not e.startswith("http")]
    for enlace in sorted(set(enlaces)):
        comprobar((BASE / unquote(enlace)).exists(), f"README: enlace roto {enlace}")
    titulos = re.findall(r"^#{2,3} (.+)$", texto, re.M)
    anclas = {re.sub(r"[^\w\- ]", "", t.lower()).replace(" ", "-") for t in titulos}
    for ancla in re.findall(r"\]\(#([^)]+)\)", texto):
        comprobar(ancla in anclas, f"README: ancla sin titulo {ancla}")
    for tipo in ("Figura", "Tabla"):
        numeros = [int(n) for n in re.findall(rf"^\*\*{tipo} (\d+)\.\*\*", texto, re.M)]
        comprobar(numeros == list(range(1, len(numeros) + 1)), f"README: numeracion de {tipo} no continua")
        prosa = re.sub(rf"^\*\*{tipo} \d+\.\*\*.*$", "", texto, flags=re.M)
        citadas = {int(n) for n in re.findall(rf"\b{tipo} (\d+)", prosa)}
        for a, b in re.findall(rf"\b{tipo}s (\d+) (?:y|a) (\d+)", prosa):
            citadas.update(range(int(a), int(b) + 1))
        comprobar(citadas == set(numeros), f"README: {tipo} sin citar {sorted(set(numeros) ^ citadas)}")
    en_disco = {p.name for p in (BASE / "figuras").glob("*.jpg")}
    comprobar(en_disco == set(re.findall(r"\[(fig\w+\.jpg)\]", texto)), "README: figuras sin usar o sin archivo")


def main():
    validar_buffers()
    jar = buscar_weka()
    if jar:
        print(f"Modelos corridos de nuevo con weka.jar: {validar_weka(jar)}")
    else:
        print("weka.jar o java no encontrados: solo se comparan los buffers guardados")
    print(f"J48 en Python y Weka: {validar_python()}/1000 predicciones iguales")
    for k in range(2, 7):
        sse, tamanos = clusteres(leer(f"c1_kmeans_iris_k{k}.txt"))
        print(f"k = {k}: SSE {sse:.4f}, tamanos {tamanos}")
    validar_readme()
    print(f"Controles realizados: {controles}")
    if errores:
        print("Validacion con errores:")
        for error in errores:
            print(f"- {error}")
        sys.exit(1)
    print("Validacion correcta")


if __name__ == "__main__":
    main()
