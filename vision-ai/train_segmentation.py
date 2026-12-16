"""Train a pothole instance-segmentation model from an Ultralytics dataset YAML.

Separate from train.py, which trains the detector used by the current Banana Pi
inference path. A segmentation checkpoint needs a segmentation-aware adapter
before it can replace that detector.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from ultralytics import YOLO


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Fine-tune a YOLO segmentation model for potholes."
    )
    parser.add_argument("--data", required=True, type=Path,
                        help="Path to an Ultralytics segmentation data.yaml.")
    parser.add_argument("--model", default="yolov8n-seg.pt",
                        help="Segmentation checkpoint or model config.")
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=8)
    parser.add_argument("--device", default="0", help="CUDA index or cpu.")
    parser.add_argument("--patience", type=int, default=20)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--project", type=Path, default=Path("output/segmentation"))
    parser.add_argument("--name", default="pothole-yolov8n-seg")
    parser.add_argument("--workers", type=int, default=4)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    data_yaml = args.data.expanduser().resolve()
    if not data_yaml.is_file():
        raise SystemExit(f"Dataset YAML not found: {data_yaml}")

    model = YOLO(args.model)
    model.train(
        task="segment",
        data=str(data_yaml),
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        patience=args.patience,
        seed=args.seed,
        workers=args.workers,
        project=str(args.project),
        name=args.name,
        pretrained=True,
        plots=True,
    )


if __name__ == "__main__":
    main()
