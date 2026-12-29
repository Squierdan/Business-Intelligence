# Práctica 9: Machine Learning en Weka

**Universidad:** Escuela Politécnica Nacional

**Facultad:** Facultad de Ingeniería de Sistemas

**Asignatura:** Business Intelligence

**Paralelo:** GR2SW

**Integrantes:**

- Elian Daniel Caizapanta Caiza
- Brandon Javier Pallo Chango
- Alexis Eduardo Sotomayor Llerena
- Francisco Javier Torres Negrete

**Fecha de entrega:** 8 de enero de 2027

**Herramientas:** Weka 3.8.6, Java (OpenJDK 11.0.33.1), Python 3.14.10, scikit-learn 1.10.0 y Matplotlib 3.11.2

---

## Índice

1. [Organización del trabajo](#1-organización-del-trabajo)
2. [Datos utilizados](#2-datos-utilizados)
3. [Parte A. Clasificación con J48](#3-parte-a-clasificación-con-j48)
   1. [Configuración y ejecución con Iris](#31-configuración-y-ejecución-con-iris)
   2. [Ejercicio A1. Lectura del árbol de Iris](#32-ejercicio-a1-lectura-del-árbol-de-iris)
   3. [Ejercicio A2. Riesgo de crédito](#33-ejercicio-a2-riesgo-de-crédito)
4. [Parte B. Clasificación con Naive Bayes](#4-parte-b-clasificación-con-naive-bayes)
   1. [Ejercicio B1. Entrenamiento contra validación cruzada](#41-ejercicio-b1-entrenamiento-contra-validación-cruzada)
   2. [B3. Predicción de una instancia nueva](#42-b3-predicción-de-una-instancia-nueva)
5. [Parte C. Clustering con SimpleKMeans](#5-parte-c-clustering-con-simplekmeans)
   1. [Ejercicio C1. Elección de k](#51-ejercicio-c1-elección-de-k)
   2. [Ejercicio C2. Descripción de los clústeres](#52-ejercicio-c2-descripción-de-los-clústeres)
   3. [Ejercicio C3. Los clústeres como segmentos de clientes](#53-ejercicio-c3-los-clústeres-como-segmentos-de-clientes)
   4. [C4. Validación con la clase real](#54-c4-validación-con-la-clase-real)
6. [Parte D. Comparación de los algoritmos](#6-parte-d-comparación-de-los-algoritmos)
7. [Punto extra. Los modelos en Python](#7-punto-extra-los-modelos-en-python)
   1. [Cómo ejecutarlo](#71-cómo-ejecutarlo)
   2. [Árbol J48 de crédito](#72-árbol-j48-de-crédito)
   3. [Naive Bayes del clima](#73-naive-bayes-del-clima)
   4. [Predicción con datos del cliente](#74-predicción-con-datos-del-cliente)
8. [Validación](#8-validación)
9. [Conclusiones](#9-conclusiones)
10. [Referencias](#10-referencias)
11. [Declaración de uso de inteligencia artificial](#11-declaración-de-uso-de-inteligencia-artificial)

---

## 1. Organización del trabajo

La práctica [1] pide entrenar e interpretar tres modelos en Weka [2]: el árbol de decisión J48, Naive Bayes y SimpleKMeans. El punto extra lleva los dos clasificadores a Python. La Tabla 1 muestra el contenido de la carpeta.

**Tabla 1.** Estructura de la carpeta de la práctica

| Carpeta | Archivos |
|---|---|
| [datos/entrada](datos/entrada/) | [iris.arff](datos/entrada/iris.arff), [loan_risk_dataset.arff](datos/entrada/loan_risk_dataset.arff), [weather.nominal.arff](datos/entrada/weather.nominal.arff) y [test.arff](datos/entrada/test.arff) |
| [datos/salida](datos/salida/), J48 | [a1_j48_iris_split66.txt](datos/salida/a1_j48_iris_split66.txt), [a1_j48_iris_cv10.txt](datos/salida/a1_j48_iris_cv10.txt), [a2_j48_loan_cv10.txt](datos/salida/a2_j48_loan_cv10.txt) |
| [datos/salida](datos/salida/), Naive Bayes | [b1_nb_weather_training.txt](datos/salida/b1_nb_weather_training.txt), [b1_nb_weather_cv10.txt](datos/salida/b1_nb_weather_cv10.txt), [b3_nb_weather_prediccion.txt](datos/salida/b3_nb_weather_prediccion.txt) |
| [datos/salida](datos/salida/), SimpleKMeans | [c1_kmeans_iris_k2.txt](datos/salida/c1_kmeans_iris_k2.txt), [c1_kmeans_iris_k3.txt](datos/salida/c1_kmeans_iris_k3.txt), [c1_kmeans_iris_k4.txt](datos/salida/c1_kmeans_iris_k4.txt), [c1_kmeans_iris_k5.txt](datos/salida/c1_kmeans_iris_k5.txt), [c1_kmeans_iris_k6.txt](datos/salida/c1_kmeans_iris_k6.txt), [c4_kmeans_iris_k3_classes.txt](datos/salida/c4_kmeans_iris_k3_classes.txt) |
| [datos/salida](datos/salida/), punto extra | [extra_j48_loan_predicciones.txt](datos/salida/extra_j48_loan_predicciones.txt), [extra_nb_weather_distribucion.txt](datos/salida/extra_nb_weather_distribucion.txt) |
| [figuras](figuras/) | Capturas del informe y gráfico del codo |
| [punto_extra](punto_extra/) | [j48_loan_risk.py](punto_extra/j48_loan_risk.py), [naive_bayes_weather.py](punto_extra/naive_bayes_weather.py), [predecir_cliente.py](punto_extra/predecir_cliente.py), [arff.py](punto_extra/arff.py), [requirements.txt](punto_extra/requirements.txt) |
| [validacion](validacion/) | [validar_resultados.py](validacion/validar_resultados.py), [graficar_codo.py](validacion/graficar_codo.py) |

Los archivos de las partes A, B y C en `datos/salida` se guardaron desde el Explorer con Save result buffer. Los dos del punto extra salieron de Weka por consola, con los comandos de la sección 7.

---

## 2. Datos utilizados

La Tabla 2 resume los cuatro archivos. Iris contiene las medidas de flores publicadas por Fisher [3] y, junto con `weather.nominal`, viene incluido en Weka [4]. El dataset de crédito se descargó del aula virtual.

**Tabla 2.** Datasets de la práctica

| Archivo | Instancias | Atributos sin la clase | Clase | Uso |
|---|---|---|---|---|
| iris.arff | 150 | 4 numéricos | 3 especies, 50 de cada una | Partes A y C |
| loan_risk_dataset.arff | 1000 | 3 nominales | risky (497) y safe (503) | Parte A y punto extra |
| weather.nominal.arff | 14 | 4 nominales | yes (9) y no (5) | Parte B y punto extra |
| test.arff | 1 | 4 nominales | `?` | Predicción de B3 |

---

## 3. Parte A. Clasificación con J48

J48 es la implementación en Weka del algoritmo C4.5 de Quinlan [5].

### 3.1. Configuración y ejecución con Iris

La Figura 1 muestra Iris cargado en Preprocess, con 150 instancias y 5 atributos. En More options se dejó Preserve order for % Split sin marcar (Figura 2), porque el archivo está ordenado por especie y al respetar ese orden la prueba tendría casi solo virginica. J48 se usó con sus parámetros por defecto: `confidenceFactor` 0.25 y `minNumObj` 2 (Figura 3).

[![Iris cargado en Preprocess](figuras/fig01_preprocess_iris.jpg)](figuras/fig01_preprocess_iris.jpg)

**Figura 1.** Dataset Iris cargado en Preprocess. Archivo: [fig01_preprocess_iris.jpg](figuras/fig01_preprocess_iris.jpg)

[![Opciones de evaluación](figuras/fig02_more_options_split.jpg)](figuras/fig02_more_options_split.jpg)

**Figura 2.** More options con Preserve order for % Split desactivado. Archivo: [fig02_more_options_split.jpg](figuras/fig02_more_options_split.jpg)

[![Parámetros de J48](figuras/fig03_j48_parametros.jpg)](figuras/fig03_j48_parametros.jpg)

**Figura 3.** Parámetros de J48. Archivo: [fig03_j48_parametros.jpg](figuras/fig03_j48_parametros.jpg)

La primera corrida usó Percentage split al 66 %. La Figura 4 corresponde a la configuración y la Figura 5 a la salida. El árbol está en la Figura 6.

[![Configuración con Percentage split](figuras/fig04_iris_split_config.jpg)](figuras/fig04_iris_split_config.jpg)

**Figura 4.** J48 configurado con Percentage split 66 %. Archivo: [fig04_iris_split_config.jpg](figuras/fig04_iris_split_config.jpg)

[![Salida con Percentage split](figuras/fig05_iris_split_salida.jpg)](figuras/fig05_iris_split_salida.jpg)

**Figura 5.** Salida de J48 con Percentage split 66 %. Archivo: [fig05_iris_split_salida.jpg](figuras/fig05_iris_split_salida.jpg)

[![Árbol de Iris](figuras/fig06_iris_arbol.jpg)](figuras/fig06_iris_arbol.jpg)

**Figura 6.** Árbol J48 de Iris. Archivo: [fig06_iris_arbol.jpg](figuras/fig06_iris_arbol.jpg)

La segunda corrida usó 10-fold cross-validation (Figuras 7 y 8).

[![Configuración con validación cruzada](figuras/fig07_iris_cv_config.jpg)](figuras/fig07_iris_cv_config.jpg)

**Figura 7.** J48 configurado con 10-fold cross-validation. Archivo: [fig07_iris_cv_config.jpg](figuras/fig07_iris_cv_config.jpg)

[![Salida con validación cruzada](figuras/fig08_iris_cv_salida.jpg)](figuras/fig08_iris_cv_salida.jpg)

**Figura 8.** Salida de J48 con 10-fold cross-validation. Archivo: [fig08_iris_cv_salida.jpg](figuras/fig08_iris_cv_salida.jpg)

La Tabla 3 compara las dos evaluaciones.

**Tabla 3.** J48 con Iris según la forma de evaluar

| Evaluación | Instancias probadas | Aciertos | Exactitud | Kappa |
|---|---|---|---|---|
| Percentage split 66 % | 51 | 49 | 96.08 % | 0.9408 |
| 10-fold cross-validation | 150 | 144 | 96.00 % | 0.9400 |

La exactitud es casi la misma. Nos quedamos con la validación cruzada porque prueba las 150 flores y no depende de qué 51 cayeron en la prueba. El árbol es igual en las dos salidas porque Weka siempre muestra el modelo entrenado con todos los datos.

### 3.2. Ejercicio A1. Lectura del árbol de Iris

Tres reglas del árbol de la Figura 6:

1. SI `petalwidth` <= 0.6 ENTONCES Iris-setosa. Cubre 50 flores sin errores.
2. SI `petalwidth` > 1.7 ENTONCES Iris-virginica. Cubre 46 flores con 1 error.
3. SI `petalwidth` > 0.6 Y `petalwidth` <= 1.7 Y `petallength` <= 4.9 ENTONCES Iris-versicolor. Cubre 48 flores con 1 error.

**¿Qué regla es más clara para una persona de negocio?** La primera. Tiene una sola condición y no se equivoca en ninguna flor.

**¿Qué atributo está en la raíz?** `petalwidth`, el ancho del pétalo. Es el que mejor separa las especies en la primera división.

**¿Qué clase sale con una regla corta?** Iris-setosa, con solo mirar si el pétalo mide 0.6 cm de ancho o menos.

**Un error de la matriz de confusión.** En la validación cruzada, 3 versicolor se clasificaron como virginica y 2 virginica como versicolor. Son las dos especies con medidas de pétalo parecidas. Con Percentage split los únicos 2 errores fueron virginica clasificadas como versicolor, y por eso el Recall de virginica baja a 0.882.

### 3.3. Ejercicio A2. Riesgo de crédito

El dataset tiene la edad (`Age`), el ingreso (`Income`) y el historial de crédito (`Loan_History`) de 1000 solicitantes. La clase `Loan_Decision` indica si son riesgosos (`risky`) o seguros (`safe`). Las Figuras 9 y 10 muestran la carga y la configuración, la Figura 11 la salida y la Figura 12 el árbol.

[![Dataset de crédito en Preprocess](figuras/fig09_preprocess_loan.jpg)](figuras/fig09_preprocess_loan.jpg)

**Figura 9.** Dataset loan_risk cargado en Preprocess. Archivo: [fig09_preprocess_loan.jpg](figuras/fig09_preprocess_loan.jpg)

[![Configuración de J48 con crédito](figuras/fig10_loan_config.jpg)](figuras/fig10_loan_config.jpg)

**Figura 10.** J48 configurado para loan_risk con 10-fold cross-validation. Archivo: [fig10_loan_config.jpg](figuras/fig10_loan_config.jpg)

[![Salida de J48 con crédito](figuras/fig11_loan_salida.jpg)](figuras/fig11_loan_salida.jpg)

**Figura 11.** Salida de J48 con loan_risk. Archivo: [fig11_loan_salida.jpg](figuras/fig11_loan_salida.jpg)

[![Árbol de crédito](figuras/fig12_loan_arbol.jpg)](figuras/fig12_loan_arbol.jpg)

**Figura 12.** Árbol J48 de loan_risk. Archivo: [fig12_loan_arbol.jpg](figuras/fig12_loan_arbol.jpg)

La exactitud fue de 100 %, con 1000 de 1000 aciertos. La Tabla 4 detalla las métricas por clase.

**Tabla 4.** Métricas por clase de J48 con loan_risk

| Clase | Precision | Recall | F-Measure | Bien clasificados | Clasificados en la otra clase |
|---|---|---|---|---|---|
| risky | 1.000 | 1.000 | 1.000 | 497 | 0 |
| safe | 1.000 | 1.000 | 1.000 | 503 | 0 |

Ningún riesgoso se clasificó como seguro. Un resultado perfecto llama la atención, así que revisamos los datos. Con tres atributos de tres valores solo existen 27 combinaciones, las 27 aparecen en el archivo y cada una tiene siempre la misma clase. Los solicitantes de cada fold de prueba repiten combinaciones que el árbol ya vio al entrenar. El 100 % indica que el árbol recuperó la regla con la que se asignó la clase, y con clientes reales esperaríamos errores.

**¿Qué variables aparecen primero?** `Loan_History` está en la raíz. Un historial bueno lleva a `safe` (355 casos) y uno malo a `risky` (320 casos), sin mirar nada más. Con historial regular el árbol revisa `Income` y, si el ingreso es medio o alto, también `Age`: los jóvenes quedan como riesgosos.

**¿Qué error es más costoso para el banco?** Aprobar a un riesgoso, porque se puede perder el monto prestado. Rechazar a un cliente seguro cuesta solo la ganancia de ese crédito.

**¿Qué métrica hay que vigilar?** El Recall de `risky`, que indica qué parte de los riesgosos detecta el modelo. Si bajara a 0.90, uno de cada diez riesgosos pasaría como seguro aunque la exactitud general siguiera alta.

---

## 4. Parte B. Clasificación con Naive Bayes

Naive Bayes calcula la probabilidad de cada clase suponiendo que los atributos son independientes entre sí [4]. El dataset `weather.nominal` tiene 14 días y la clase `play`, que indica si se juega o no (Figura 13).

[![Dataset weather en Preprocess](figuras/fig13_preprocess_weather.jpg)](figuras/fig13_preprocess_weather.jpg)

**Figura 13.** Dataset weather.nominal cargado en Preprocess. Archivo: [fig13_preprocess_weather.jpg](figuras/fig13_preprocess_weather.jpg)

### 4.1. Ejercicio B1. Entrenamiento contra validación cruzada

El modelo se evaluó primero con Use training set (Figuras 14 y 15) y luego con 10-fold cross-validation (Figuras 16 y 17). La Tabla 5 compara los resultados.

[![Configuración con Use training set](figuras/fig14_nb_entrenamiento_config.jpg)](figuras/fig14_nb_entrenamiento_config.jpg)

**Figura 14.** Naive Bayes configurado con Use training set. Archivo: [fig14_nb_entrenamiento_config.jpg](figuras/fig14_nb_entrenamiento_config.jpg)

[![Salida con Use training set](figuras/fig15_nb_entrenamiento_salida.jpg)](figuras/fig15_nb_entrenamiento_salida.jpg)

**Figura 15.** Salida de Naive Bayes con Use training set. Archivo: [fig15_nb_entrenamiento_salida.jpg](figuras/fig15_nb_entrenamiento_salida.jpg)

[![Configuración con validación cruzada](figuras/fig16_nb_cv_config.jpg)](figuras/fig16_nb_cv_config.jpg)

**Figura 16.** Naive Bayes configurado con 10-fold cross-validation. Archivo: [fig16_nb_cv_config.jpg](figuras/fig16_nb_cv_config.jpg)

[![Salida con validación cruzada](figuras/fig17_nb_cv_salida.jpg)](figuras/fig17_nb_cv_salida.jpg)

**Figura 17.** Salida de Naive Bayes con 10-fold cross-validation. Archivo: [fig17_nb_cv_salida.jpg](figuras/fig17_nb_cv_salida.jpg)

**Tabla 5.** Naive Bayes con weather.nominal según la forma de evaluar

| Evaluación | Aciertos | Exactitud | Kappa | yes como yes | yes como no | no como yes | no como no |
|---|---|---|---|---|---|---|---|
| Use training set | 13 de 14 | 92.86 % | 0.8372 | 9 | 0 | 1 | 4 |
| 10-fold cross-validation | 8 de 14 | 57.14 % | -0.0244 | 7 | 2 | 4 | 1 |

**¿Cuál evaluación es más realista?** La validación cruzada, porque cada día se predice con un modelo que no lo usó para entrenar.

**¿Cambia la matriz de confusión?** Sí. Los errores pasan de 1 a 6 y casi todos están en la clase `no`: de 5 días en que no se jugó, solo reconoce 1. El Kappa negativo dice que el modelo no acierta más de lo que se lograría al azar.

**¿Por qué una exactitud alta en entrenamiento no garantiza un buen modelo?** Porque se lo evalúa con los mismos días de los que sacó los conteos. Es una medida optimista: muestra qué tan bien repite lo que ya vio. Aquí la diferencia es de unos 36 puntos, y con 14 registros cada día pesa mucho.

### 4.2. B3. Predicción de una instancia nueva

Se creó [test.arff](datos/entrada/test.arff) con el mismo encabezado de `weather.nominal` y una sola instancia con la clase desconocida: `overcast,mild,high,TRUE,?`. La Figura 18 la muestra en el ARFF Viewer, donde la celda sin valor aparece en gris.

[![Archivo test.arff en el visor](figuras/fig18_test_arff.jpg)](figuras/fig18_test_arff.jpg)

**Figura 18.** Archivo test.arff en el ARFF Viewer. Archivo: [fig18_test_arff.jpg](figuras/fig18_test_arff.jpg)

El archivo se cargó como Supplied test set (Figuras 19 y 20) y en More options se eligió PlainText en Output predictions (Figura 21).

[![Instancia de prueba cargada](figuras/fig19_test_instances.jpg)](figuras/fig19_test_instances.jpg)

**Figura 19.** Ventana Test Instances con test.arff. Archivo: [fig19_test_instances.jpg](figuras/fig19_test_instances.jpg)

[![Configuración con Supplied test set](figuras/fig20_nb_supplied_config.jpg)](figuras/fig20_nb_supplied_config.jpg)

**Figura 20.** Naive Bayes configurado con Supplied test set. Archivo: [fig20_nb_supplied_config.jpg](figuras/fig20_nb_supplied_config.jpg)

[![Output predictions en PlainText](figuras/fig21_output_predictions.jpg)](figuras/fig21_output_predictions.jpg)

**Figura 21.** More options con Output predictions en PlainText. Archivo: [fig21_output_predictions.jpg](figuras/fig21_output_predictions.jpg)

[![Predicción de Naive Bayes](figuras/fig22_nb_prediccion.jpg)](figuras/fig22_nb_prediccion.jpg)

**Figura 22.** Predicción de Naive Bayes para la instancia de prueba. Archivo: [fig22_nb_prediccion.jpg](figuras/fig22_nb_prediccion.jpg)

El modelo predice `yes` con probabilidad 0.667 (Figura 22), es decir, sí se juega, con una confianza moderada. El resumen de Weka marca 0 instancias evaluadas porque la clase real es `?` y no hay con qué comparar. Esta misma combinación existe en el entrenamiento con clase `yes`, así que el resultado es coherente con los datos, pero no sirve como prueba de generalización.

---

## 5. Parte C. Clustering con SimpleKMeans

K-means agrupa los registros alrededor de k centroides [6]. Se usó SimpleKMeans con distancia euclidiana y semilla 10 (Figura 23). La clase se excluyó con Ignore attributes (Figura 24) y la evaluación quedó en Use training set (Figura 25).

[![Parámetros de SimpleKMeans](figuras/fig23_kmeans_parametros.jpg)](figuras/fig23_kmeans_parametros.jpg)

**Figura 23.** Parámetros de SimpleKMeans. Archivo: [fig23_kmeans_parametros.jpg](figuras/fig23_kmeans_parametros.jpg)

[![Atributo class ignorado](figuras/fig24_ignore_attributes.jpg)](figuras/fig24_ignore_attributes.jpg)

**Figura 24.** Atributo class seleccionado en Ignore attributes. Archivo: [fig24_ignore_attributes.jpg](figuras/fig24_ignore_attributes.jpg)

[![Configuración de Cluster](figuras/fig25_kmeans_config.jpg)](figuras/fig25_kmeans_config.jpg)

**Figura 25.** Pestaña Cluster configurada. Archivo: [fig25_kmeans_config.jpg](figuras/fig25_kmeans_config.jpg)

### 5.1. Ejercicio C1. Elección de k

El algoritmo se corrió con k de 2 a 6 (Figuras 26 a 30). La Tabla 6 reúne el error de cada corrida y la Figura 31 lo grafica.

[![Salida con k = 2](figuras/fig26_kmeans_k2.jpg)](figuras/fig26_kmeans_k2.jpg)

**Figura 26.** SimpleKMeans con k = 2. Archivo: [fig26_kmeans_k2.jpg](figuras/fig26_kmeans_k2.jpg)

[![Salida con k = 3](figuras/fig27_kmeans_k3.jpg)](figuras/fig27_kmeans_k3.jpg)

**Figura 27.** SimpleKMeans con k = 3. Archivo: [fig27_kmeans_k3.jpg](figuras/fig27_kmeans_k3.jpg)

[![Salida con k = 4](figuras/fig28_kmeans_k4.jpg)](figuras/fig28_kmeans_k4.jpg)

**Figura 28.** SimpleKMeans con k = 4. Archivo: [fig28_kmeans_k4.jpg](figuras/fig28_kmeans_k4.jpg)

[![Salida con k = 5](figuras/fig29_kmeans_k5.jpg)](figuras/fig29_kmeans_k5.jpg)

**Figura 29.** SimpleKMeans con k = 5. Archivo: [fig29_kmeans_k5.jpg](figuras/fig29_kmeans_k5.jpg)

[![Salida con k = 6](figuras/fig30_kmeans_k6.jpg)](figuras/fig30_kmeans_k6.jpg)

**Figura 30.** SimpleKMeans con k = 6. Archivo: [fig30_kmeans_k6.jpg](figuras/fig30_kmeans_k6.jpg)

**Tabla 6.** Error intra-clúster según k

| k | Within-cluster SSE | Reducción respecto al k anterior | Tamaño de los clústeres |
|---|---|---|---|
| 2 | 12.1437 | No aplica | 100, 50 |
| 3 | 6.9981 | 42.37 % | 61, 50, 39 |
| 4 | 5.5328 | 20.94 % | 42, 29, 29, 50 |
| 5 | 5.1308 | 7.27 % | 27, 26, 27, 50, 20 |
| 6 | 4.6870 | 8.65 % | 22, 19, 25, 50, 16, 18 |

[![Gráfico del codo](figuras/fig31_codo_kmeans.jpg)](figuras/fig31_codo_kmeans.jpg)

**Figura 31.** Método del codo para elegir k. Archivo: [fig31_codo_kmeans.jpg](figuras/fig31_codo_kmeans.jpg)

Elegimos **k = 3**, sin mirar todavía la especie. Al pasar de 2 a 3 clústeres el error baja 42.37 %, y desde ahí cada clúster adicional aporta bastante menos. El paso a k = 4 todavía reduce 20.94 %, pero lo hace partiendo grupos que ya estaban juntos, y el grupo de 50 flores se mantiene igual en todas las corridas. El error siempre tiende a bajar cuando sube k, por lo que el valor más bajo no sirve como criterio.

### 5.2. Ejercicio C2. Descripción de los clústeres

La Tabla 7 tiene los centroides de k = 3 en centímetros. La Figura 32 muestra los grupos según el largo y el ancho del pétalo.

**Tabla 7.** Centroides de SimpleKMeans con k = 3

| Atributo | Clúster 0 | Clúster 1 | Clúster 2 |
|---|---|---|---|
| sepallength | 5.8885 | 5.0060 | 6.8462 |
| sepalwidth | 2.7377 | 3.4180 | 3.0821 |
| petallength | 4.3967 | 1.4640 | 5.7026 |
| petalwidth | 1.4180 | 0.2440 | 2.0795 |
| Registros | 61 (41 %) | 50 (33 %) | 39 (26 %) |

[![Visualizador de clústeres](figuras/fig32_kmeans_visualizador.jpg)](figuras/fig32_kmeans_visualizador.jpg)

**Figura 32.** Clústeres de k = 3 según petallength y petalwidth. Archivo: [fig32_kmeans_visualizador.jpg](figuras/fig32_kmeans_visualizador.jpg)

- **Clúster 0, flores medianas:** pétalo de tamaño intermedio (4.40 x 1.42 cm) y el sépalo más angosto.
- **Clúster 1, flores de pétalo pequeño:** pétalo muy corto y delgado (1.46 x 0.24 cm), con el sépalo más corto y más ancho.
- **Clúster 2, flores grandes:** los valores más altos en largo de sépalo y en las dos medidas del pétalo (5.70 x 2.08 cm).

Los atributos que más los diferencian son `petallength` y `petalwidth`. El clúster 0 tiene más registros, con 61.

### 5.3. Ejercicio C3. Los clústeres como segmentos de clientes

Para nombrar un segmento se miran los atributos en los que su centroide se aleja más de los otros, y el tamaño del grupo para saber a cuántos clientes llega la acción. La Tabla 8 plantea el caso como si las medidas fueran niveles de compra, de menor a mayor.

**Tabla 8.** Los clústeres vistos como segmentos de clientes

| Clúster | Segmento | Acción comercial |
|---|---|---|
| 1, valores bajos (33 %) | Clientes ocasionales | Cupón para la segunda compra con fecha de vencimiento |
| 0, valores medios (41 %) | Clientes regulares | Combos y venta cruzada para subir el monto de cada compra |
| 2, valores altos (26 %) | Clientes de alto valor | Programa de fidelidad con atención preferente |

**¿Por qué la etiqueta de negocio no tiene que coincidir con una clase conocida?** Porque el clúster se arma por parecido entre registros, sin una respuesta correcta de por medio. El segmento sirve si separa clientes que conviene tratar distinto y si permite decidir algo, aunque no exista una columna con ese nombre.

### 5.4. C4. Validación con la clase real

Con k = 3 ya elegido, se corrió Classes to clusters evaluation (Figura 33) solo para comparar los grupos con la especie. La salida está en la Figura 34 y el cruce en la Tabla 9.

[![Configuración de Classes to clusters](figuras/fig33_classes_config.jpg)](figuras/fig33_classes_config.jpg)

**Figura 33.** SimpleKMeans configurado con Classes to clusters evaluation. Archivo: [fig33_classes_config.jpg](figuras/fig33_classes_config.jpg)

[![Salida de Classes to clusters](figuras/fig34_classes_to_clusters.jpg)](figuras/fig34_classes_to_clusters.jpg)

**Figura 34.** Salida de Classes to clusters evaluation. Archivo: [fig34_classes_to_clusters.jpg](figuras/fig34_classes_to_clusters.jpg)

**Tabla 9.** Especies por clúster

| Especie | Clúster 0 | Clúster 1 | Clúster 2 |
|---|---|---|---|
| Iris-setosa | 0 | 50 | 0 |
| Iris-versicolor | 47 | 0 | 3 |
| Iris-virginica | 14 | 0 | 36 |

Weka asigna el clúster 0 a versicolor, el 1 a setosa y el 2 a virginica. Quedan 17 flores fuera de su grupo, el 11.33 %. Setosa sale completa y la confusión está entre versicolor y virginica, igual que con J48. La clase no intervino en la formación de los grupos ni en la elección de k.

---

## 6. Parte D. Comparación de los algoritmos

**Tabla 10.** Algoritmo adecuado según la necesidad

| Situación | J48 | Naive Bayes | SimpleKMeans |
|---|---|---|---|
| Existe una variable objetivo conocida | Sí | Sí | No |
| Se necesitan reglas fáciles de explicar | Muy adecuado | Menos visual | No aplica como clasificador |
| Se desean probabilidades de clase | Posible | Muy adecuado | No |
| Se desean descubrir segmentos sin etiqueta | No | No | Muy adecuado |

La Tabla 10 coincide con lo que vimos en la práctica. J48 entregó reglas que un analista de crédito puede leer directamente, como rechazar a quien tiene mal historial. Naive Bayes dio una probabilidad de 0.667 para el día de prueba, que ayuda a saber cuánto confiar en la respuesta. SimpleKMeans encontró tres grupos en Iris sin conocer la especie. Para aprobar créditos usaríamos J48, y para segmentar clientes sin etiquetas, SimpleKMeans.

---

## 7. Punto extra. Los modelos en Python

Se llevaron a Python el árbol J48 de crédito y el Naive Bayes del clima, y un tercer script pide los datos al cliente y muestra la predicción de cada uno.

### 7.1. Cómo ejecutarlo

Desde la raíz del repositorio:

```bat
pip install -r "Practica 9\punto_extra\requirements.txt"
python "Practica 9\punto_extra\j48_loan_risk.py"
python "Practica 9\punto_extra\naive_bayes_weather.py"
python "Practica 9\punto_extra\predecir_cliente.py"
```

Los modelos y `predecir_cliente.py` usan solo la biblioteca estándar. scikit-learn hace falta para la comparación de `j48_loan_risk.py`, y Matplotlib para el gráfico del codo.

Las predicciones de Weka que sirven de referencia se generaron desde la carpeta `Practica 9` con estos comandos:

```bat
java -cp weka.jar weka.classifiers.trees.J48 -t datos/entrada/loan_risk_dataset.arff -T datos/entrada/loan_risk_dataset.arff -C 0.25 -M 2 -classifications "weka.classifiers.evaluation.output.prediction.PlainText"
java -cp weka.jar weka.classifiers.bayes.NaiveBayes -t datos/entrada/weather.nominal.arff -T datos/entrada/test.arff -classifications "weka.classifiers.evaluation.output.prediction.PlainText -distribution -decimals 6"
```

### 7.2. Árbol J48 de crédito

[j48_loan_risk.py](punto_extra/j48_loan_risk.py) escribe el árbol de la Figura 12 con `if` y `else`, con una salida por cada una de sus 9 hojas. Luego predice los 1000 solicitantes y compara cada resultado con el de Weka (Figura 35). También entrena un `DecisionTreeClassifier(criterion="entropy")` de scikit-learn [7]. La Tabla 11 muestra la coincidencia.

[![Ejecución de j48_loan_risk.py](figuras/fig35_terminal_j48.jpg)](figuras/fig35_terminal_j48.jpg)

**Figura 35.** Comparación del árbol en Python con Weka y scikit-learn. Archivo: [fig35_terminal_j48.jpg](figuras/fig35_terminal_j48.jpg)

**Tabla 11.** Coincidencia de los modelos en Python con Weka

| Modelo | Casos comparados | Iguales a Weka | Coincidencia |
|---|---|---|---|
| J48 traducido a `if` y `else` | 1000 | 1000 | 100.00 % |
| DecisionTreeClassifier con entropía | 1000 | 1000 | 100.00 % |
| Naive Bayes, clase y probabilidades de B3 | 1 | 1 | 100.00 % |

El árbol de scikit-learn da las mismas predicciones con 5 hojas en lugar de 9. Sus divisiones son binarias y puede juntar en una rama a los solicitantes de edad media y mayores, mientras que J48 abre una rama por cada valor.

### 7.3. Naive Bayes del clima

[naive_bayes_weather.py](punto_extra/naive_bayes_weather.py) calcula las probabilidades a partir de los conteos y suma 1 a cada uno, como hace Weka, para que ningún valor quede en cero. Para la instancia de B3:

```text
yes: 10/16 x 5/12 x 5/12 x 4/11 x 4/11 = 0.014348
no:   6/16 x 1/8  x 3/8  x 5/7  x 4/7  = 0.007175
P(yes) = 0.014348 / (0.014348 + 0.007175) = 0.6666
```

Con 6 decimales, Python y Weka dan `yes` 0.666644 y `no` 0.333356 (Figura 36).

[![Ejecución de naive_bayes_weather.py](figuras/fig36_terminal_naive_bayes.jpg)](figuras/fig36_terminal_naive_bayes.jpg)

**Figura 36.** Naive Bayes en Python para la instancia de B3. Archivo: [fig36_terminal_naive_bayes.jpg](figuras/fig36_terminal_naive_bayes.jpg)

### 7.4. Predicción con datos del cliente

[predecir_cliente.py](punto_extra/predecir_cliente.py) pregunta por un solicitante de crédito y por un día del clima. Se puede responder con el número o el nombre de la opción, y si la respuesta no es válida vuelve a preguntar. En la Figura 37 se escribió un 5 a propósito y el programa lo rechazó. El solicitante joven, de ingresos medios e historial regular sale riesgoso, con la regla que lo explica, y para el día nublado muestra las probabilidades de jugar y de no jugar.

[![Ejecución de predecir_cliente.py](figuras/fig37_terminal_predecir_cliente.jpg)](figuras/fig37_terminal_predecir_cliente.jpg)

**Figura 37.** Predicción con datos ingresados por consola. Archivo: [fig37_terminal_predecir_cliente.jpg](figuras/fig37_terminal_predecir_cliente.jpg)

---

## 8. Validación

El script [validar_resultados.py](validacion/validar_resultados.py) vuelve a correr los modelos con `weka.jar` y compara los resultados con los archivos de [datos/salida](datos/salida/) y con este README. La Tabla 12 resume los controles.

**Tabla 12.** Controles del script de validación

| Control | Resultado |
|---|---|
| Exactitud y matriz de confusión de las cinco corridas de J48 y Naive Bayes | Correcto |
| SSE y tamaño de los clústeres para k de 2 a 6 | Correcto |
| Classes to clusters con 17 flores fuera de su grupo | Correcto |
| Predicción de B3 y sus probabilidades | Correcto |
| J48 y Naive Bayes en Python iguales a Weka | Correcto |
| Las 27 combinaciones de loan_risk tienen una sola clase | Correcto |
| Cifras, enlaces, anclas y numeración del README | Correcto |

```bat
python "Practica 9\validacion\validar_resultados.py"
```

```text
Modelos corridos de nuevo con weka.jar: 13
J48 en Python y Weka: 1000/1000 predicciones iguales
k = 2: SSE 12.1437, tamanos [100, 50]
k = 3: SSE 6.9981, tamanos [61, 50, 39]
k = 4: SSE 5.5328, tamanos [42, 29, 29, 50]
k = 5: SSE 5.1308, tamanos [27, 26, 27, 50, 20]
k = 6: SSE 4.6870, tamanos [22, 19, 25, 50, 16, 18]
Controles realizados: 134
Validacion correcta
```

Si Weka está en otra carpeta, la ruta se indica en la variable de entorno `WEKA_JAR`. Sin `weka.jar` o sin Java en el PATH, el script compara solo los archivos guardados.

---

## 9. Conclusiones

La forma de evaluar cambia la lectura de un modelo. Naive Bayes pasó de 92.86 % sobre el entrenamiento a 57.14 % con validación cruzada, y solo el segundo valor sirve para decidir si se usa. En Iris, J48 se mantuvo en 96 % con las dos evaluaciones.

El 100 % de J48 en crédito se explica por los datos: 27 combinaciones repetidas en 1000 registros, cada una con una sola clase. En un banco habría que probarlo con solicitantes reales y seguir el Recall de los riesgosos antes que la exactitud.

Con SimpleKMeans, el error y los centroides alcanzaron para elegir tres grupos y ponerles nombre. La comparación con la especie, hecha al final, dejó 11.33 % de las flores fuera de su grupo.

Los dos clasificadores escritos en Python dan las mismas predicciones que Weka, porque siguen las mismas reglas y los mismos conteos.

---

## 10. Referencias

[1] Escuela Politécnica Nacional, Facultad de Ingeniería de Sistemas, "Práctica 9. Machine Learning en Weka," guía de práctica de la asignatura Business Intelligence, Quito, Ecuador, 2026.

[2] M. Hall, E. Frank, G. Holmes, B. Pfahringer, P. Reutemann e I. H. Witten, "The WEKA data mining software: an update," *ACM SIGKDD Explorations Newsletter*, vol. 11, n.º 1, pp. 10-18, 2009.

[3] R. A. Fisher, "The use of multiple measurements in taxonomic problems," *Annals of Eugenics*, vol. 7, n.º 2, pp. 179-188, 1936.

[4] I. H. Witten, E. Frank, M. A. Hall y C. J. Pal, *Data Mining: Practical Machine Learning Tools and Techniques*, 4.ª ed. Cambridge, MA, EE. UU.: Morgan Kaufmann, 2017.

[5] J. R. Quinlan, *C4.5: Programs for Machine Learning*. San Mateo, CA, EE. UU.: Morgan Kaufmann, 1993.

[6] J. MacQueen, "Some methods for classification and analysis of multivariate observations," en *Proc. 5th Berkeley Symp. Mathematical Statistics and Probability*, vol. 1, 1967, pp. 281-297.

[7] F. Pedregosa et al., "Scikit-learn: Machine learning in Python," *Journal of Machine Learning Research*, vol. 12, pp. 2825-2830, 2011.

---

## 11. Declaración de uso de inteligencia artificial

En la elaboración de este trabajo se utilizó el asistente de inteligencia artificial Claude para el análisis de la guía, la ejecución de los modelos en Weka y la toma de capturas, la escritura de los scripts del punto extra y de validación, y la redacción del informe.

**Porcentaje de uso de inteligencia artificial: 30 %**
