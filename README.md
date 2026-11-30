# Road Defect Mapping Using Computer Vision

[Leer en español](README.es.md)

**v0.1.0 candidate for owner review.** Author of the bachelor’s thesis: Xavier Moreno Oliva, Universitat Politècnica de Catalunya, June 2025.

This edition provides a local command-line tool for evaluating road-defect predictions and preparing cross-validation manifests. It includes synthetic labels and predictions. It requires Python 3.12 or 3.13, with the standard library as its only runtime dependency.

## Run the synthetic example

Extract the package and open a terminal in the extracted folder. Run:

```sh
python -m road_defect evaluate --labels examples/labels --predictions examples/predictions
python -m road_defect split --manifest examples/fold-input.json
python -m unittest discover -s tests -v
```

The example contains one annotated sample and one negative sample. The high-confidence false positive comes first in the confidence ranking for class D00. It gives D00 an AP of 0.5 and a four-class mAP of **0.875** at IoU 0.50. This number describes the synthetic example.

## Evaluate your own predictions

Each named image needs a `.txt` file with `class cx cy width height` rows in the ground-truth folder. An empty file represents a negative image. A missing prediction file represents no predictions. Matching uses the filename stem and normalized bounding boxes.

Use `--prediction-format ultralytics` for `class cx cy width height confidence`. Use `--prediction-format thesis` for `class confidence cx cy width height`. The class indices are 0 for D00 (cracks), 1 for D10 (worn road markings), 2 for D20 (potholes) and 3 for D40 (manhole covers). Apply the equivalent class mapping before evaluation.

The tool reports per-class AP, precision, recall, F1 and TP/FP/FN at the chosen IoU threshold. AP uses an interpolated precision envelope, ranked by confidence across images. The macro averages use all four classes. The evaluator takes text only and leaves dataset files in place.

The split tool uses explicit group identifiers, such as a capture sequence. It keeps related images together within validation folds. This split method is intended for new experiments. The historical thesis splits remain a separate source of evidence.

## Thesis workflow and results

The thesis trained an Ultralytics YOLO11l detector on RDD2022, fine-tuned it with the smaller Road Damage Detection dataset and compared model averaging with prediction ensembling. Weighted Boxes Fusion combines predicted boxes across models. Weights & Biases recorded the historical training experiments.

| Evaluation | Metric | Result |
| --- | --- | ---: |
| Five-fold validation | Precision | 0.704 ± 0.010 |
| Five-fold validation | Recall | 0.632 ± 0.006 |
| Five-fold validation | mAP@0.50 | 0.690 ± 0.005 |
| Five-fold validation | mAP@0.50–0.95 | 0.378 ± 0.004 |
| Held-out test | mAP@0.50, mean of the five fold models | 0.529 |
| Held-out test | mAP@0.50, ensemble with Weighted Boxes Fusion | 0.566 |

The dispersion shown for validation is the standard deviation across folds. Figures come from Tables 4.1 and 4.2 of the thesis. This candidate tests the evaluation stage independently. Reproducing model training and the historical figures requires the original data split, weights and environment. [UPC thesis](https://upcommons.upc.edu/server/api/core/bitstreams/8a34cbb0-28f9-4d07-8dc9-e9a979de3df1/content)

## Data and release scope

Obtain RDD2022 and Road Damage Detection from the sources below. Record the dataset version, class mapping, attribution and permissions before using or sharing data. Training and inference take place in a separate ML environment and can export predictions in the documented text format.

- RDD2022, Arya et al., CRDDC 2022. [Source on Figshare](https://doi.org/10.6084/m9.figshare.21431547.v1)
- Road Damage Detection, new-workspace-kj87b. [Source on Roboflow Universe](https://universe.roboflow.com/new-workspace-kj87b/road-damage-detection-iicdh)

This candidate includes evaluation, split preparation, synthetic examples and tests. The proposed release excludes data, images, model weights, experiment logs and the original Git history. Distribution awaits owner review and licensing confirmation.

The project owner manages changes to the official repository. Pull requests
are limited to invited collaborators. See the [proposed usage terms](LICENSE).
