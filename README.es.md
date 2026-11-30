# Road Defect Mapping Using Computer Vision

[Read in English](README.md)

**Candidato v0.1.0 para revisión del titular.** Autor del TFG: Xavier Moreno Oliva, Universitat Politècnica de Catalunya, junio de 2025.

Esta edición ofrece una herramienta de terminal para evaluar detecciones de defectos viales y preparar particiones de validación cruzada. Incluye etiquetas y predicciones sintéticas. Funciona con Python 3.12 o 3.13 y su única dependencia de ejecución es la biblioteca estándar.

## Ejecutar el ejemplo sintético

Descomprime el paquete y abre una terminal en la carpeta extraída. Ejecuta:

```sh
python -m road_defect evaluate --labels examples/labels --predictions examples/predictions
python -m road_defect split --manifest examples/fold-input.json
python -m unittest discover -s tests -v
```

El ejemplo contiene una muestra anotada y otra negativa. Para D00, la predicción con mayor confianza es un falso positivo. El AP de D00 es 0,5 y el mAP de las cuatro clases a IoU 0,50 es **0,875**. Este valor corresponde al ejemplo sintético.

## Evaluar predicciones propias

Cada imagen necesita un archivo `.txt` con filas `clase cx cy ancho alto` en la carpeta de anotaciones. Un archivo vacío representa una imagen negativa. La ausencia de un archivo de predicciones equivale a cero predicciones. El evaluador empareja los archivos por el nombre sin extensión y usa cajas normalizadas.

Usa `--prediction-format ultralytics` para `clase cx cy ancho alto confianza`. Usa `--prediction-format thesis` para `clase confianza cx cy ancho alto`. Los índices de clase son 0 para D00 (grietas), 1 para D10 (pintura vial deteriorada), 2 para D20 (baches) y 3 para D40 (tapas de alcantarilla). Aplica el mapa de clases correspondiente antes de evaluar.

La herramienta calcula AP, precisión, exhaustividad, F1 y TP/FP/FN por clase al umbral IoU elegido. El AP integra la envolvente de precisión con las predicciones ordenadas por confianza. Las medias macro utilizan las cuatro clases. La CLI lee anotaciones en texto y conserva los archivos de datos en su lugar.

Para nuevos experimentos, la herramienta de particiones acepta identificadores de grupo, como una secuencia de captura. Mantiene las imágenes relacionadas juntas en cada partición de validación. Las particiones históricas del TFG se conservan como evidencia independiente.

## Método y resultados del TFG

El TFG entrenó un detector Ultralytics YOLO11l en RDD2022, lo ajustó con el conjunto reducido Road Damage Detection y comparó el promedio de modelos con la combinación de predicciones. Weighted Boxes Fusion combina las cajas predichas por varios modelos. Weights & Biases registró los experimentos de entrenamiento.

| Evaluación | Métrica | Resultado |
| --- | --- | ---: |
| Validación cruzada de cinco particiones | Precisión | 0,704 ± 0,010 |
| Validación cruzada de cinco particiones | Exhaustividad | 0,632 ± 0,006 |
| Validación cruzada de cinco particiones | mAP@0,50 | 0,690 ± 0,005 |
| Validación cruzada de cinco particiones | mAP@0,50–0,95 | 0,378 ± 0,004 |
| Prueba reservada | mAP@0,50, media de los cinco modelos | 0,529 |
| Prueba reservada | mAP@0,50, combinación con Weighted Boxes Fusion | 0,566 |

La dispersión indicada en validación es la desviación estándar entre particiones. Los datos proceden de los cuadros 4.1 y 4.2 de la memoria. Este candidato permite probar la fase de evaluación de forma independiente. Reproducir el entrenamiento y las cifras históricas requiere la partición de datos, los pesos y el entorno originales. [Memoria de la UPC](https://upcommons.upc.edu/server/api/core/bitstreams/8a34cbb0-28f9-4d07-8dc9-e9a979de3df1/content)

## Datos y alcance de la edición

Obtén RDD2022 y Road Damage Detection de las fuentes citadas. Registra la versión, el mapa de clases, la atribución y los permisos antes de usar o compartir datos. El entrenamiento y la inferencia se ejecutan en un entorno de ML independiente y pueden exportar predicciones en el formato de texto anterior.

- RDD2022, Arya et al., CRDDC 2022. [Depósito en Figshare](https://doi.org/10.6084/m9.figshare.21431547.v1)
- Road Damage Detection, new-workspace-kj87b. [Ficha en Roboflow Universe](https://universe.roboflow.com/new-workspace-kj87b/road-damage-detection-iicdh)

Este candidato incluye evaluación, preparación de particiones, ejemplos sintéticos y pruebas. La edición propuesta excluye datos, imágenes, pesos, registros de experimentos e historial del repositorio original. La distribución queda pendiente de revisión y confirmación de la licencia por el titular.

El autor gestiona los cambios del repositorio oficial. Las pull requests
están limitadas a colaboradores invitados. Consulta los [términos de uso propuestos](LICENSE).
