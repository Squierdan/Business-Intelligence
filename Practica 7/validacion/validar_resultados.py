import csv
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

CSV = Path(__file__).resolve().parent.parent / "datos" / "salud.csv"

with open(CSV, encoding="utf-8-sig", newline="") as f:
    filas = list(csv.DictReader(f))

assert len(filas) == 100
for r in filas:
    assert Decimal(r["cost_medicine"]) + Decimal(r["cost_procedure"]) == Decimal(r["total_cost"]), r["visit_id"]

total = sum(Decimal(r["total_cost"]) for r in filas)
emergencias = sum(int(r["is_emergency"]) for r in filas)
pacientes = {(r["patient_id"], r["patient_age"], r["patient_gender"]) for r in filas}
print(f"Visitas: {len(filas)}  Emergencias: {emergencias}  Costo total: {total}")
print(f"Filas de dim_paciente esperadas: {len(pacientes)}")
assert total == Decimal("99128.05") and emergencias == 39 and len(pacientes) == 100

print("\nPregunta 1: costo total por especialidad, ciudad y mes")
p1 = defaultdict(Decimal)
for r in filas:
    p1[(r["specialty"], r["city"], r["visit_date"][:7])] += Decimal(r["total_cost"])
for clave in sorted(p1):
    print(*clave, p1[clave], sep=" | ")
assert len(p1) == 48 and sum(p1.values()) == total

print("\nPregunta 2: ciudades con más emergencias por mes y género")
p2 = Counter()
for r in filas:
    if r["is_emergency"] == "1":
        p2[(r["visit_date"][:7], r["patient_gender"], r["city"])] += 1
grupos = sorted({(m, g) for m, g, _ in p2})
for m, g in grupos:
    conteo = {c: n for (mm, gg, c), n in p2.items() if (mm, gg) == (m, g)}
    maximo = max(conteo.values())
    print(m, g, ", ".join(sorted(c for c, n in conteo.items() if n == maximo)), maximo, sep=" | ")

print("\nPregunta 3: costo promedio por diagnóstico y seguro, y ciudad más alta")
combo = defaultdict(list)
ciudad = defaultdict(list)
for r in filas:
    costo = Decimal(r["total_cost"])
    combo[(r["diagnosis_group"], r["insurance_type"])].append(costo)
    ciudad[(r["diagnosis_group"], r["insurance_type"], r["city"])].append(costo)
for clave in sorted(combo):
    promedio = sum(combo[clave]) / len(combo[clave])
    por_ciudad = {c: sum(v) / len(v) for (d, s, c), v in ciudad.items() if (d, s) == clave}
    maximo = max(por_ciudad.values())
    mejores = ", ".join(sorted(c for c, v in por_ciudad.items() if v == maximo))
    print(*clave, len(combo[clave]), round(promedio, 2), mejores, round(maximo, 2), sep=" | ")

print("\nValidacion correcta")
