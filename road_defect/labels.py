from collections import defaultdict
from dataclasses import dataclass
from math import isfinite
from pathlib import Path
import re

CLASSES = ("D00", "D10", "D20", "D40")
Box = tuple[float, float, float, float]


@dataclass(frozen=True)
class Detection:
    image_id: str
    class_id: int
    box: Box
    confidence: float = 1.0


def is_sample_id(value: object) -> bool:
    return isinstance(value, str) and bool(re.fullmatch(r"[\w][\w.-]{0,254}", value))


def _files(directory: Path) -> dict[str, Path]:
    if not directory.is_dir():
        raise ValueError("Provide an existing annotation directory.")
    files = {}
    for path in sorted(directory.glob("*.txt")):
        if path.is_symlink() or not path.is_file() or not is_sample_id(path.stem):
            raise ValueError("Annotation directories must contain ordinary .txt files with valid sample identifiers.")
        if path.stem.casefold() in files:
            raise ValueError("Annotation filenames must be unique, ignoring case.")
        files[path.stem.casefold()] = path
    return files


def _read(path: Path, format_name: str) -> list[Detection]:
    expected_fields = 5 if format_name == "ground-truth" else 6
    detections = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        fields = line.split()
        if not fields:
            continue
        if len(fields) != expected_fields:
            raise ValueError(f"{path.name}, line {line_number}: expected {expected_fields} fields.")
        try:
            class_id = int(fields[0])
            if format_name == "thesis":
                confidence, cx, cy, width, height = map(float, fields[1:])
            else:
                cx, cy, width, height = map(float, fields[1:5])
                confidence = float(fields[5]) if format_name == "ultralytics" else 1.0
        except ValueError as exc:
            raise ValueError(f"{path.name}, line {line_number}: invalid numeric field.") from exc
        if not 0 <= class_id < len(CLASSES):
            raise ValueError(f"{path.name}, line {line_number}: class index must be between 0 and 3.")
        if not all(isfinite(value) and 0 <= value <= 1 for value in (cx, cy, width, height, confidence)):
            raise ValueError(f"{path.name}, line {line_number}: expected finite values between 0 and 1.")
        if width == 0 or height == 0:
            raise ValueError(f"{path.name}, line {line_number}: box dimensions must be positive.")
        box = (cx - width / 2, cy - height / 2, cx + width / 2, cy + height / 2)
        detections.append(Detection(path.stem.casefold(), class_id, box, confidence))
    return detections


def load_annotations(ground_truth: Path, predictions: Path, prediction_format: str):
    reference = _files(ground_truth)
    predicted = _files(predictions)
    if not reference:
        raise ValueError("Ground truth requires at least one .txt file. Use an empty file for a negative image.")
    if predicted.keys() - reference.keys():
        raise ValueError("Each prediction file must correspond to a ground-truth sample, including negative images.")

    ground_truth_by_class = defaultdict(list)
    predictions_by_class = defaultdict(list)
    for sample in reference.values():
        for detection in _read(sample, "ground-truth"):
            ground_truth_by_class[detection.class_id].append(detection)
    for sample in predicted.values():
        for detection in _read(sample, prediction_format):
            predictions_by_class[detection.class_id].append(detection)
    return len(reference), ground_truth_by_class, predictions_by_class
