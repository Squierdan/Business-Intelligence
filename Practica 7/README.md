# Práctica 7: Modelo estrella, vista materializada y consultas MOLAP

**Universidad:** Escuela Politécnica Nacional

**Facultad:** Facultad de Ingeniería de Sistemas

**Asignatura:** Business Intelligence

**Paralelo:** GR2SW

**Integrantes:**

- Elian Daniel Caizapanta Caiza
- Brandon Javier Pallo Chango
- Alexis Eduardo Sotomayor Llerena
- Francisco Javier Torres Negrete

**Fecha de entrega:** 7 de diciembre de 2026

**Herramientas:** PostgreSQL 17 y pgAdmin 4

---

## Índice

1. [Objetivo y contenido de la carpeta](#1-objetivo-y-contenido-de-la-carpeta)
2. [Datos de origen](#2-datos-de-origen)
3. [Modelo estrella](#3-modelo-estrella)
4. [Creación y carga en PostgreSQL](#4-creación-y-carga-en-postgresql)
5. [Vista materializada](#5-vista-materializada)
6. [Consultas MOLAP y respuestas](#6-consultas-molap-y-respuestas)
   1. [Costo total por especialidad, ciudad y mes](#61-costo-total-por-especialidad-ciudad-y-mes)
   2. [Ciudades con más emergencias por mes y género](#62-ciudades-con-más-emergencias-por-mes-y-género)
   3. [Costo promedio por diagnóstico y tipo de seguro](#63-costo-promedio-por-diagnóstico-y-tipo-de-seguro)
7. [Validación](#7-validación)
8. [Conclusiones](#8-conclusiones)
9. [Referencias](#9-referencias)
10. [Declaración de uso de inteligencia artificial](#10-declaración-de-uso-de-inteligencia-artificial)

---

## 1. Objetivo y contenido de la carpeta

La tarea pide construir un modelo estrella con los datos de atenciones hospitalarias del archivo `salud.csv`, crear sobre él una vista materializada y responder tres preguntas con consultas MOLAP. Todo se implementó en la base `Datawarehouse5` de PostgreSQL. La Tabla 1 describe los archivos entregados.

**Tabla 1.** Contenido de la carpeta

| Carpeta | Archivo | Contenido |
|---|---|---|
| [datos](datos/) | [salud.csv](datos/salud.csv) | Archivo de origen con 100 visitas |
| [sql](sql/) | [01_modelo_estrella.sql](sql/01_modelo_estrella.sql) | Tabla de staging con los datos del CSV, dimensiones, tabla de hechos y su carga |
| [sql](sql/) | [02_vista_materializada.sql](sql/02_vista_materializada.sql) | Vista materializada `mv_cubo_atenciones`, índices y conciliación con la tabla de hechos |
| [sql](sql/) | [03_consultas_molap.sql](sql/03_consultas_molap.sql) | Consultas que responden las tres preguntas |
| [validacion](validacion/) | [validar_resultados.py](validacion/validar_resultados.py) | Recalcula las respuestas en Python directamente desde el CSV |
| [figuras](figuras/) | fig02 a fig09 | Capturas de la ejecución en pgAdmin |

Los scripts se ejecutan en orden en el Query Tool de `Datawarehouse5`. Cada uno elimina primero los objetos que crea, así que se pueden volver a ejecutar sin errores.

---

## 2. Datos de origen

`salud.csv` tiene 100 visitas entre el 5 de enero y el 3 de marzo de 2023, en cinco ciudades: Quito, Guayaquil, Cuenca, Loja y Ambato. Cada fila trae la fecha, el paciente con su edad y género, la ciudad, el departamento, el médico, la especialidad, el diagnóstico, el tipo de procedimiento, el tipo de seguro, si fue emergencia, los días de estancia, los costos y el resultado. En todas las filas `total_cost` es igual a `cost_medicine` más `cost_procedure`, y el costo total de las 100 visitas es 99 128.05.

Antes de diseñar el modelo se revisó la consistencia de los datos. La Tabla 2 resume lo encontrado y cómo se resolvió.

**Tabla 2.** Problemas de calidad encontrados

| Hallazgo | Ejemplo | Decisión |
|---|---|---|
| Tres pacientes aparecen con edad o género distinto en visitas diferentes | `patient_id` 142 figura como F de 37 años y como M de 38 años | `dim_paciente` guarda una fila por combinación de identificador, edad y género, y la tabla de hechos busca la clave con los tres campos |
| Un mismo médico aparece con varias especialidades | El médico 22 figura en Cardiología, Neumología y Medicina General | La especialidad es una dimensión propia y `doctor_id` queda en la tabla de hechos como dimensión degenerada |
| `is_emergency` vale 1 también fuera del departamento de Emergencias | 39 visitas marcadas como emergencia, pero solo 22 en ese departamento | La pregunta 2 cuenta emergencias con el indicador `is_emergency` y no con el departamento |
| Registros poco coherentes | La visita 80 es de un paciente M de 72 años en Ginecología con diagnóstico Embarazo | Se conservan sin cambios porque no hay una regla confiable para corregirlos |

---

## 3. Modelo estrella

El grano de la tabla de hechos es una visita. `fact_atencion` guarda como medidas el indicador de emergencia, los días de estancia y los tres costos, y se relaciona con nueve dimensiones [1]. La Figura 1 muestra el modelo y la Tabla 3 describe cada dimensión.

```mermaid
erDiagram
    dim_fecha ||--o{ fact_atencion : fecha_key
    dim_paciente ||--o{ fact_atencion : paciente_key
    dim_ciudad ||--o{ fact_atencion : ciudad_key
    dim_departamento ||--o{ fact_atencion : departamento_key
    dim_especialidad ||--o{ fact_atencion : especialidad_key
    dim_diagnostico ||--o{ fact_atencion : diagnostico_key
    dim_procedimiento ||--o{ fact_atencion : procedimiento_key
    dim_seguro ||--o{ fact_atencion : seguro_key
    dim_resultado ||--o{ fact_atencion : resultado_key
    fact_atencion {
        int visit_id PK
        int fecha_key FK
        int paciente_key FK
        int ciudad_key FK
        int departamento_key FK
        int especialidad_key FK
        int diagnostico_key FK
        int procedimiento_key FK
        int seguro_key FK
        int resultado_key FK
        int doctor_id
        smallint es_emergencia
        int dias_estancia
        numeric costo_medicina
        numeric costo_procedimiento
        numeric costo_total
    }
    dim_fecha {
        int fecha_key PK
        date fecha
        int anio
        int trimestre
        int mes
        varchar nombre_mes
        varchar anio_mes
        int dia
        varchar dia_semana
    }
    dim_paciente {
        int paciente_key PK
        int patient_id
        int edad
        varchar grupo_etario
        varchar genero
    }
    dim_ciudad {
        int ciudad_key PK
        varchar ciudad
    }
    dim_departamento {
        int departamento_key PK
        varchar departamento
    }
    dim_especialidad {
        int especialidad_key PK
        varchar especialidad
    }
    dim_diagnostico {
        int diagnostico_key PK
        varchar diagnostico
    }
    dim_procedimiento {
        int procedimiento_key PK
        varchar procedimiento
    }
    dim_seguro {
        int seguro_key PK
        varchar tipo_seguro
    }
    dim_resultado {
        int resultado_key PK
        varchar resultado
    }
```

**Figura 1.** Modelo estrella de atenciones hospitalarias, con `fact_atencion` al centro y sus nueve dimensiones.

**Tabla 3.** Dimensiones del modelo

| Dimensión | Clave | Atributos | Filas |
|---|---|---|---|
| `dim_fecha` | `fecha_key` con formato AAAAMMDD | Fecha, año, trimestre, mes, nombre del mes, año y mes, día y día de la semana | 55 |
| `dim_paciente` | `paciente_key SERIAL` | Identificador, edad, grupo etario y género | 100 |
| `dim_ciudad` | `ciudad_key SERIAL` | Ciudad | 5 |
| `dim_departamento` | `departamento_key SERIAL` | Departamento del hospital | 5 |
| `dim_especialidad` | `especialidad_key SERIAL` | Especialidad médica | 6 |
| `dim_diagnostico` | `diagnostico_key SERIAL` | Grupo de diagnóstico | 7 |
| `dim_procedimiento` | `procedimiento_key SERIAL` | Tipo de procedimiento | 5 |
| `dim_seguro` | `seguro_key SERIAL` | Tipo de seguro | 4 |
| `dim_resultado` | `resultado_key SERIAL` | Resultado de la atención | 4 |

Las dimensiones usan claves sustitutas, salvo la de fecha, que usa una clave inteligente AAAAMMDD por ser estable y fácil de leer [1]. `visit_id` se mantiene como clave primaria de la tabla de hechos porque identifica cada visita en el sistema de origen.

---

## 4. Creación y carga en PostgreSQL

El script [01_modelo_estrella.sql](sql/01_modelo_estrella.sql) crea la tabla `stg_salud` con las 100 filas del CSV como sentencias `INSERT`, de modo que la carga no depende de la ruta del archivo en cada equipo. Después crea las dimensiones y la tabla de hechos con sus claves foráneas, llena cada dimensión con los valores distintos de staging y carga los hechos uniendo staging con las dimensiones para obtener las claves. La Figura 2 muestra el resultado: 100 visitas en staging y 100 hechos.

[![Carga del modelo estrella](figuras/fig02_modelo_cargado.jpg)](figuras/fig02_modelo_cargado.jpg)

**Figura 2.** Ejecución de 01_modelo_estrella.sql en pgAdmin con el número de filas de cada tabla y las tablas creadas en el esquema public.

La Figura 3 muestra las primeras filas de `fact_atencion`. Para que entren en pantalla se seleccionaron las claves que usan las consultas, el médico y las medidas.

[![Muestra de la tabla de hechos](figuras/fig03_muestra_fact_atencion.jpg)](figuras/fig03_muestra_fact_atencion.jpg)

**Figura 3.** Primeras 15 filas de fact_atencion con las claves de fecha, paciente, ciudad, especialidad, diagnóstico y seguro, el médico y las medidas.

---

## 5. Vista materializada

En un esquema MOLAP los datos se precalculan y se guardan agregados en un cubo, de modo que las consultas leen resultados ya resumidos en lugar de recorrer el detalle [2], [3]. En PostgreSQL ese comportamiento se reproduce con una vista materializada: a diferencia de una vista normal, guarda físicamente el resultado de su consulta y solo se recalcula con `REFRESH MATERIALIZED VIEW` [4].

El script [02_vista_materializada.sql](sql/02_vista_materializada.sql) crea `mv_cubo_atenciones`, que agrega la tabla de hechos por año, mes, ciudad, especialidad, diagnóstico, tipo de seguro y género. Estas son todas las dimensiones que usan las tres preguntas. La vista guarda el número de visitas, las emergencias, los días de estancia y la suma de cada costo. No guarda promedios, porque el promedio de varios promedios no es el promedio real; el costo promedio se calcula en cada consulta como la suma de costos dividida para la suma de visitas.

Las 100 visitas quedan resumidas en 89 celdas del cubo. Se crearon dos índices, uno por mes y ciudad y otro por diagnóstico y seguro, que son los filtros más usados en las consultas. La Figura 4 muestra la creación de la vista y la conciliación con la tabla de hechos: la vista conserva las 100 visitas, las 39 emergencias y el costo total de 99 128.05.

[![Vista materializada](figuras/fig04_vista_materializada.jpg)](figuras/fig04_vista_materializada.jpg)

**Figura 4.** Creación de mv_cubo_atenciones y conciliación de visitas, emergencias y costo total contra fact_atencion.

---

## 6. Consultas MOLAP y respuestas

Las consultas están en [03_consultas_molap.sql](sql/03_consultas_molap.sql) y leen solo la vista materializada. Usan las operaciones de agregación de PostgreSQL para cubos, `ROLLUP` y `CUBE`, y funciones de ventana para encontrar los valores máximos con empates [5], [6].

### 6.1. Costo total por especialidad, ciudad y mes

La primera consulta agrupa con `ROLLUP (especialidad, ciudad, anio_mes)`, que es la operación de roll-up del cubo: además de cada combinación de especialidad, ciudad y mes, devuelve el subtotal de cada ciudad dentro de la especialidad, el subtotal de cada especialidad y el total general. Son 81 filas, que muestra la Figura 5. La segunda consulta presenta lo mismo pivotado, con un mes por columna, en la Figura 6.

[![Costo por especialidad, ciudad y mes con ROLLUP](figuras/fig05_p1_rollup.jpg)](figuras/fig05_p1_rollup.jpg)

**Figura 5.** Consulta con ROLLUP y parte final de su resultado, con los subtotales de Traumatología y el total general de las 81 filas.

[![Costo por especialidad, ciudad y mes pivotado](figuras/fig06_p1_pivot.jpg)](figuras/fig06_p1_pivot.jpg)

**Figura 6.** Costo total por especialidad y ciudad con una columna por mes. Se ven las primeras 18 de 26 filas; el resultado completo está en la Tabla 4.

La Tabla 4 resume el resultado. Una celda vacía significa que no hubo atenciones de esa especialidad en esa ciudad durante el mes. Marzo solo tiene datos hasta el día 3.

**Tabla 4.** Costo total de atención por especialidad, ciudad y mes de 2023

| Especialidad | Ciudad | Enero | Febrero | Marzo | Total |
|---|---|---:|---:|---:|---:|
| Cardiología | Ambato | | 454.00 | | 454.00 |
| Cardiología | Cuenca | 855.50 | 384.00 | | 1 239.50 |
| Cardiología | Guayaquil | | 222.00 | | 222.00 |
| Cardiología | Loja | | 196.00 | 218.00 | 414.00 |
| Cardiología | Quito | 539.70 | 200.00 | | 739.70 |
| Ginecología | Ambato | 214.00 | 218.00 | | 432.00 |
| Ginecología | Guayaquil | 1 170.00 | | | 1 170.00 |
| Ginecología | Loja | | 648.00 | | 648.00 |
| Ginecología | Quito | 1 115.00 | | | 1 115.00 |
| Medicina General | Ambato | 1 076.00 | 284.00 | | 1 360.00 |
| Medicina General | Cuenca | 1 580.50 | 979.00 | | 2 559.50 |
| Medicina General | Guayaquil | 1 286.30 | 2 418.00 | | 3 704.30 |
| Medicina General | Loja | 1 854.00 | 803.00 | 206.00 | 2 863.00 |
| Medicina General | Quito | 448.90 | 3 737.00 | 280.00 | 4 465.90 |
| Neumología | Ambato | 250.00 | 238.00 | | 488.00 |
| Neumología | Cuenca | | 250.00 | | 250.00 |
| Neumología | Guayaquil | | 490.00 | 222.00 | 712.00 |
| Neumología | Loja | 202.00 | 1 585.00 | | 1 787.00 |
| Neumología | Quito | 1 010.40 | 464.00 | | 1 474.40 |
| Oncología | Ambato | 4 350.00 | | | 4 350.00 |
| Oncología | Guayaquil | 280.00 | | | 280.00 |
| Oncología | Loja | 8 920.00 | 1 216.00 | | 10 136.00 |
| Traumatología | Ambato | 826.00 | 16 001.00 | 3 620.00 | 20 447.00 |
| Traumatología | Cuenca | 3 810.00 | 9 820.00 | 884.00 | 14 514.00 |
| Traumatología | Guayaquil | 4 568.75 | 2 684.00 | | 7 252.75 |
| Traumatología | Quito | 4 910.00 | 11 140.00 | | 16 050.00 |
| **Total** | | **39 267.05** | **54 431.00** | **5 430.00** | **99 128.05** |

Traumatología concentra 58 263.75, el 58.8 % del costo total, por las cirugías mayores de fracturas, que superan los 3 000 cada una. Le siguen Medicina General con 14 952.70 y Oncología con 14 766.00. La celda más alta es Traumatología en Ambato en febrero, con 16 001.00. Por ciudad, Ambato tiene el mayor costo, 27 531.00, y Guayaquil el menor, 13 341.05. Febrero es el mes más costoso porque también es el de más visitas, 56 frente a 38 de enero.

### 6.2. Ciudades con más emergencias por mes y género

La consulta suma las emergencias de la vista por mes, género y ciudad, que equivale a cortar el cubo en esas tres dimensiones. Después ordena las ciudades dentro de cada mes y género con `RANK()`, que da el mismo puesto a las ciudades empatadas, y se queda con el primer puesto [6]. Así la respuesta muestra todas las ciudades con el máximo y no una sola elegida al azar. La Figura 7 muestra el resultado y la Tabla 5 lo resume.

[![Ciudades con más emergencias por mes y género](figuras/fig07_p2_emergencias.jpg)](figuras/fig07_p2_emergencias.jpg)

**Figura 7.** Ciudad o ciudades con el mayor número de emergencias en cada mes y género.

**Tabla 5.** Ciudad o ciudades con más emergencias por mes y género

| Mes | Género | Ciudad o ciudades | Emergencias |
|---|---|---|---:|
| Enero | F | Guayaquil | 3 |
| Enero | M | Loja | 3 |
| Febrero | F | Ambato y Quito | 3 |
| Febrero | M | Quito | 5 |
| Marzo | F | Quito | 1 |
| Marzo | M | Ambato | 1 |

Quito aparece en cuatro de los seis grupos y tiene el valor más alto, 5 emergencias de pacientes M en febrero. En febrero y género F hay empate entre Ambato y Quito. Los resultados de marzo tienen poco peso porque solo incluyen tres días y una emergencia por género.

### 6.3. Costo promedio por diagnóstico y tipo de seguro

La consulta calcula el costo promedio por visita de cada combinación de diagnóstico y tipo de seguro. Luego calcula el mismo promedio por ciudad dentro de cada combinación y, con `RANK()`, identifica la ciudad o ciudades donde es más alto. La Figura 8 muestra el resultado y la Tabla 6 lo resume.

[![Costo promedio por diagnóstico y seguro](figuras/fig08_p3_promedio.jpg)](figuras/fig08_p3_promedio.jpg)

**Figura 8.** Costo promedio por visita según diagnóstico y tipo de seguro, con la ciudad o ciudades de promedio más alto. Se ven 21 de las 23 filas; el resultado completo está en la Tabla 6.

**Tabla 6.** Costo promedio por visita por diagnóstico y tipo de seguro

| Diagnóstico | Seguro | Visitas | Costo promedio | Ciudad o ciudades con el promedio más alto | Promedio en esa ciudad |
|---|---|---:|---:|---|---:|
| Cáncer | Mixto | 2 | 2 315.00 | Ambato | 4 350.00 |
| Cáncer | Privado | 4 | 2 393.75 | Loja | 2 393.75 |
| Cáncer | Publico | 1 | 235.00 | Loja | 235.00 |
| Cáncer | Sin seguro | 1 | 326.00 | Loja | 326.00 |
| Covid-19 | Mixto | 1 | 280.00 | Quito | 280.00 |
| Covid-19 | Publico | 6 | 500.25 | Cuenca | 1 580.50 |
| Covid-19 | Sin seguro | 1 | 282.00 | Guayaquil | 282.00 |
| Diabetes | Privado | 4 | 216.08 | Guayaquil | 228.30 |
| Diabetes | Publico | 5 | 194.80 | Cuenca | 200.50 |
| Embarazo | Privado | 2 | 218.00 | Ambato y Loja | 218.00 |
| Embarazo | Publico | 5 | 585.80 | Guayaquil | 1 170.00 |
| Fractura | Mixto | 10 | 1 536.80 | Quito | 2 526.67 |
| Fractura | Privado | 10 | 2 216.68 | Quito | 3 610.00 |
| Fractura | Publico | 9 | 2 329.44 | Ambato | 2 680.33 |
| Fractura | Sin seguro | 3 | 461.63 | Guayaquil | 568.00 |
| Hipertensión | Mixto | 1 | 222.00 | Guayaquil | 222.00 |
| Hipertensión | Privado | 3 | 208.00 | Ambato | 232.00 |
| Hipertensión | Publico | 10 | 215.12 | Guayaquil | 328.00 |
| Hipertensión | Sin seguro | 1 | 218.00 | Loja | 218.00 |
| Neumonía | Mixto | 4 | 836.25 | Quito | 1 385.00 |
| Neumonía | Privado | 4 | 231.00 | Ambato | 244.00 |
| Neumonía | Publico | 10 | 726.04 | Loja | 1 124.00 |
| Neumonía | Sin seguro | 3 | 322.00 | Guayaquil | 341.00 |

La combinación con el costo promedio más alto es Cáncer con seguro Privado, 2 393.75 por visita, seguida de Fractura con seguro Publico, 2 329.44. El promedio más alto por ciudad es el de Cáncer con seguro Mixto en Ambato, 4 350.00, aunque corresponde a una sola cirugía mayor. Varias combinaciones tienen una o dos visitas, así que su promedio depende de un caso puntual y debe leerse con cuidado.

Como resumen, la consulta final usa `CUBE (diagnostico, tipo_seguro)` para obtener el promedio de cada diagnóstico con todos los seguros, de cada seguro con todos los diagnósticos y el promedio general [5]. La Figura 9 muestra el resultado.

[![Resumen con CUBE](figuras/fig09_p3_cube.jpg)](figuras/fig09_p3_cube.jpg)

**Figura 9.** Costo promedio por diagnóstico, por tipo de seguro y general, obtenido con CUBE.

Fractura, 1 871.40, y Cáncer, 1 845.75, son los diagnósticos más costosos por visita, y Diabetes el más barato, 204.26. Entre los seguros, Mixto tiene el promedio más alto, 1 324.72, y los pacientes sin seguro el más bajo, 352.99, porque sus visitas son sobre todo consultas. El promedio general es 991.28 por visita.

---

## 7. Validación

El script [validar_resultados.py](validacion/validar_resultados.py) recalcula las tres respuestas en Python, solo con la biblioteca estándar y directamente desde `salud.csv`, sin pasar por PostgreSQL. Comprueba que el costo total de cada fila sea la suma de sus componentes, que haya 100 visitas, 39 emergencias y 99 128.05 de costo total, y que existan 100 combinaciones de paciente. Sus resultados coinciden con los de las Tablas 4, 5 y 6. Para ejecutarlo, desde la raíz del repositorio:

```bat
python "Practica 7\validacion\validar_resultados.py"
```

El script termina con el mensaje `Validacion correcta` cuando todos los controles pasan.

---

## 8. Conclusiones

El modelo estrella con la visita como grano y nueve dimensiones permite responder las tres preguntas sin volver a los datos de origen. La revisión previa fue necesaria: los pacientes con edad o género distinto entre visitas y los médicos con varias especialidades habrían roto las claves si se usaba solo el identificador, y contar emergencias por departamento habría dejado fuera 17 de las 39.

La vista materializada cumple el papel del cubo MOLAP: guarda los agregados precalculados por mes, ciudad, especialidad, diagnóstico, seguro y género, y las consultas trabajan sobre ella con `ROLLUP`, `CUBE` y funciones de ventana. Guardar sumas y conteos en lugar de promedios permitió calcular correctamente el costo promedio en cualquier nivel de agregación.

En los resultados, Traumatología explica más de la mitad del costo total y Ambato es la ciudad con mayor gasto. Quito es la ciudad que más se repite con el mayor número de emergencias. Por diagnóstico y seguro, Cáncer con seguro Privado tiene el costo promedio más alto por visita, aunque con tan pocos registros varios promedios dependen de una sola atención.

---

## 9. Referencias

[1] R. Kimball y M. Ross, *The Data Warehouse Toolkit: The Definitive Guide to Dimensional Modeling*, 3.ª ed. Indianapolis, IN, EE. UU.: Wiley, 2013.

[2] S. Chaudhuri y U. Dayal, "An overview of data warehousing and OLAP technology," *ACM SIGMOD Record*, vol. 26, no. 1, pp. 65-74, 1997.

[3] J. Gray, S. Chaudhuri, A. Bosworth, A. Layman, D. Reichart, M. Venkatrao, F. Pellow y H. Pirahesh, "Data cube: A relational aggregation operator generalizing group-by, cross-tab, and sub-totals," *Data Mining and Knowledge Discovery*, vol. 1, no. 1, pp. 29-53, 1997.

[4] PostgreSQL Global Development Group, "CREATE MATERIALIZED VIEW," *PostgreSQL 17 Documentation*. [En línea]. Disponible en: https://www.postgresql.org/docs/17/sql-creatematerializedview.html. [Accedido: 7-dic-2026].

[5] PostgreSQL Global Development Group, "GROUPING SETS, CUBE, and ROLLUP," *PostgreSQL 17 Documentation*. [En línea]. Disponible en: https://www.postgresql.org/docs/17/queries-table-expressions.html#QUERIES-GROUPING-SETS. [Accedido: 7-dic-2026].

[6] PostgreSQL Global Development Group, "Window Functions," *PostgreSQL 17 Documentation*. [En línea]. Disponible en: https://www.postgresql.org/docs/17/tutorial-window.html. [Accedido: 7-dic-2026].

---

## 10. Declaración de uso de inteligencia artificial

En la elaboración de este trabajo se utilizó el asistente de inteligencia artificial Claude como apoyo en la revisión de los datos, en la escritura de los scripts SQL y del script de validación, en la ejecución de las consultas en pgAdmin y en la redacción y el formato del informe en Markdown. Las decisiones de diseño y la revisión final fueron del grupo.

**Porcentaje de uso de inteligencia artificial: 70 %**
