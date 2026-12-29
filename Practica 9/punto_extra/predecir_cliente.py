"""Pide los datos por consola y predice con los dos modelos de la practica."""

import unicodedata

import j48_loan_risk
import naive_bayes_weather

SOLICITANTE = (
    ("edad", "Edad", (("young", "joven"), ("middle-aged", "mediana edad"), ("senior", "adulto mayor"))),
    ("ingreso", "Ingresos", (("low", "bajos"), ("medium", "medios"), ("high", "altos"))),
    ("historial", "Historial de crédito", (("poor", "malo"), ("average", "regular"), ("good", "bueno"))),
)

DIA = (
    ("outlook", "Cielo", (("sunny", "soleado"), ("overcast", "nublado"), ("rainy", "lluvioso"))),
    ("temperature", "Temperatura", (("hot", "calor"), ("mild", "templado"), ("cool", "fresco"))),
    ("humidity", "Humedad", (("high", "alta"), ("normal", "normal"))),
    ("windy", "Viento", (("TRUE", "sí"), ("FALSE", "no"))),
)


def normalizar(texto):
    """Quita tildes, espacios y mayúsculas para comparar respuestas."""
    descompuesto = unicodedata.normalize("NFD", texto.strip().lower())
    return "".join(c for c in descompuesto if not unicodedata.combining(c))


def pedir(etiqueta, opciones):
    """Repite la pregunta hasta recibir el número, el nombre o el valor de Weka."""
    menu = "  ".join(f"{i}) {nombre}" for i, (_, nombre) in enumerate(opciones, 1))
    while True:
        respuesta = normalizar(input(f"{etiqueta}  {menu}: "))
        for i, (valor, nombre) in enumerate(opciones, 1):
            if respuesta in (str(i), normalizar(nombre), valor.lower()):
                return valor
        print(f"  Opción no válida. Escribe un número del 1 al {len(opciones)}.")


def pedir_datos(preguntas):
    return {clave: pedir(etiqueta, opciones) for clave, etiqueta, opciones in preguntas}


def mostrar_credito(datos):
    clase, regla = j48_loan_risk.predecir(**datos)
    texto = "riesgoso (risky)" if clase == "risky" else "seguro (safe)"
    print(f"\nPredicción de J48: {texto}")
    print(f"Regla: SI {regla.replace(', ', ' Y ')} ENTONCES {clase}\n")


def mostrar_clima(datos):
    modelo = naive_bayes_weather.entrenar()
    clase, distribucion = modelo.predecir(datos)
    print(f"\nPredicción de Naive Bayes: {'sí se juega (yes)' if clase == 'yes' else 'no se juega (no)'}")
    for c in modelo.clases:
        factores = " x ".join(f"{modelo.condicional(a, datos[a], c):.3f}" for a in modelo.atributos)
        print(f"  {c:<3} {modelo.a_priori(c):.3f} x {factores}  ->  {distribucion[c]:.3f}")


def main():
    print("Solicitante de crédito")
    mostrar_credito(pedir_datos(SOLICITANTE))
    print("Día del clima")
    mostrar_clima(pedir_datos(DIA))


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nPrograma cancelado.")
