import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from road_defect.evaluation import evaluate, iou
from road_defect.labels import Detection, load_annotations
from road_defect.splits import make_folds


class EvaluationTests(unittest.TestCase):
    def test_intersection_over_union(self):
        self.assertAlmostEqual(iou((0, 0, 1, 1), (0.5, 0, 1.5, 1)), 1 / 3)
        self.assertEqual(iou((0, 0, 1, 1), (1, 0, 2, 1)), 0)

    def test_ranking_and_one_match_per_reference(self):
        box = (0.1, 0.1, 0.4, 0.4)
        truth = {0: [Detection("a", 0, box)]}
        predictions = {0: [Detection("b", 0, box, 0.99), Detection("a", 0, box, 0.9), Detection("a", 0, box, 0.8)]}
        result = evaluate(2, truth, predictions)
        self.assertEqual(result["classes"]["D00"]["tp"], 1)
        self.assertEqual(result["classes"]["D00"]["fp"], 2)
        self.assertAlmostEqual(result["classes"]["D00"]["ap"], 0.5)
        self.assertAlmostEqual(result["macro"]["map"], 0.125)

    def test_missing_predictions_and_both_prediction_formats(self):
        with TemporaryDirectory() as folder:
            labels = Path(folder) / "labels"
            predictions = Path(folder) / "predictions"
            labels.mkdir()
            predictions.mkdir()
            (labels / "a.txt").write_text("0 0.5 0.5 0.4 0.4", encoding="utf-8")
            inputs = load_annotations(labels, predictions, "thesis")
            self.assertEqual(evaluate(*inputs)["classes"]["D00"]["fn"], 1)

            for format_name, row in (
                ("thesis", "0 0.9 0.5 0.5 0.4 0.4"),
                ("ultralytics", "0 0.5 0.5 0.4 0.4 0.9"),
            ):
                (predictions / "a.txt").write_text(row, encoding="utf-8")
                self.assertEqual(evaluate(*load_annotations(labels, predictions, format_name))["classes"]["D00"]["ap"], 1)

            (predictions / "a.txt").write_text("0 0.5 0.5 0.4 0.4 nan", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "finite values"):
                load_annotations(labels, predictions, "ultralytics")
            (predictions / "b.txt").touch()
            with self.assertRaisesRegex(ValueError, "ground-truth sample"):
                load_annotations(labels, predictions, "ultralytics")


class SplitTests(unittest.TestCase):
    def test_groups_stay_together_and_each_sample_is_validated_once(self):
        records = [{"id": f"x{i}", "group": f"g{i // 2}"} for i in range(10)]
        result = make_folds(records, 5, 42)
        self.assertEqual(result, make_folds(list(reversed(records)), 5, 42))
        validation = []
        for fold in result["folds"]:
            self.assertFalse(set(fold["train"]) & set(fold["validation"]))
            self.assertEqual(len(fold["validation"]), 2)
            validation.extend(fold["validation"])
        self.assertEqual(sorted(validation), [row["id"] for row in records])
        with self.assertRaisesRegex(ValueError, "unique"):
            make_folds([*records, {"id": "X0", "group": "other"}], 5, 42)


class CommandTests(unittest.TestCase):
    def test_synthetic_evaluation(self):
        output = subprocess.check_output([
            sys.executable, "-m", "road_defect", "evaluate",
            "--labels", "examples/labels", "--predictions", "examples/predictions",
        ], text=True)
        report = json.loads(output)
        self.assertEqual(report["images"], 2)
        self.assertEqual(report["macro"]["map"], 0.875)

    def test_synthetic_split(self):
        output = subprocess.check_output([
            sys.executable, "-m", "road_defect", "split", "--manifest", "examples/fold-input.json",
        ], text=True)
        self.assertEqual(len(json.loads(output)["folds"]), 5)


if __name__ == "__main__":
    unittest.main()
