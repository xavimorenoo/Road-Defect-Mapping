from collections import defaultdict
from statistics import fmean

from .labels import Box, CLASSES, Detection


def iou(left: Box, right: Box) -> float:
    width = max(0.0, min(left[2], right[2]) - max(left[0], right[0]))
    height = max(0.0, min(left[3], right[3]) - max(left[1], right[1]))
    intersection = width * height
    if intersection == 0:
        return 0.0
    left_area = (left[2] - left[0]) * (left[3] - left[1])
    right_area = (right[2] - right[0]) * (right[3] - right[1])
    return intersection / (left_area + right_area - intersection)


def _average_precision(recalls: list[float], precisions: list[float]) -> float:
    envelope = precisions.copy()
    for index in range(len(envelope) - 2, -1, -1):
        envelope[index] = max(envelope[index], envelope[index + 1])

    previous_recall = 0.0
    ap = 0.0
    for recall, precision in zip(recalls, envelope):
        ap += (recall - previous_recall) * precision
        previous_recall = recall
    return ap


def _evaluate_class(truth: list[Detection], predictions: list[Detection], threshold: float) -> dict:
    references = defaultdict(list)
    for target in truth:
        references[target.image_id].append(target.box)

    sorted_predictions = sorted(predictions, key=lambda item: -item.confidence)
    matched = set()
    total = len(truth)
    tp = 0
    precisions = []
    recalls = []
    for observed, prediction in enumerate(sorted_predictions, 1):
        overlaps = (
            (iou(prediction.box, box), index)
            for index, box in enumerate(references.get(prediction.image_id, ()))
            if (prediction.image_id, index) not in matched
        )
        overlap, index = max(overlaps, key=lambda pair: pair[0], default=(0.0, -1))
        if overlap >= threshold:
            matched.add((prediction.image_id, index))
            tp += 1
        precisions.append(tp / observed)
        recalls.append(tp / total if total else 0.0)

    precision = precisions[-1] if precisions else 0.0
    recall = recalls[-1] if recalls else 0.0
    return {
        "ap": _average_precision(recalls, precisions),
        "precision": precision,
        "recall": recall,
        "f1": 2 * precision * recall / (precision + recall) if precision + recall else 0.0,
        "tp": tp,
        "fp": len(sorted_predictions) - tp,
        "fn": total - tp,
    }


def evaluate(image_count: int, truth: dict, predictions: dict, threshold: float = 0.5) -> dict:
    if not 0 < threshold <= 1:
        raise ValueError("IoU threshold must be greater than 0 and no greater than 1.")
    rows = {
        name: _evaluate_class(truth.get(index, []), predictions.get(index, []), threshold)
        for index, name in enumerate(CLASSES)
    }
    macro = {key: fmean(row[key] for row in rows.values()) for key in ("ap", "precision", "recall", "f1")}
    macro["map"] = macro.pop("ap")
    return {"images": image_count, "iou_threshold": threshold, "macro": macro, "classes": rows}
