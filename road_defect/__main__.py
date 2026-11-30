import argparse
import json
from pathlib import Path

from .evaluation import evaluate
from .labels import load_annotations
from .splits import make_folds


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m road_defect")
    commands = parser.add_subparsers(dest="command", required=True)
    evaluate_command = commands.add_parser("evaluate", help="Score paired YOLO label and prediction directories.")
    evaluate_command.add_argument("--labels", type=Path, required=True)
    evaluate_command.add_argument("--predictions", type=Path, required=True)
    evaluate_command.add_argument(
        "--prediction-format",
        choices=("ultralytics", "thesis"),
        default="ultralytics",
        help="Select confidence as the last field (ultralytics) or the second field (thesis).",
    )
    evaluate_command.add_argument("--iou", type=float, default=0.5)
    split_command = commands.add_parser("split", help="Generate group-aware cross-validation manifests.")
    split_command.add_argument("--manifest", type=Path, required=True)
    split_command.add_argument("--folds", type=int, default=5)
    split_command.add_argument("--seed", type=int, default=42)

    args = parser.parse_args()
    try:
        if args.command == "evaluate":
            images, truth, predictions = load_annotations(args.labels, args.predictions, args.prediction_format)
            output = evaluate(images, truth, predictions, args.iou)
        else:
            manifest = json.loads(args.manifest.read_text(encoding="utf-8-sig"))
            output = make_folds(manifest, args.folds, args.seed)
    except OSError:
        parser.error("Unable to read the selected input. Check that it exists and is accessible.")
    except ValueError as exc:
        parser.error(str(exc))

    print(json.dumps(output, indent=2, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
