from __future__ import annotations

import argparse
import csv
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

from classifier import GESTURE_LABELS
from mediapipe_detector import MediaPipeHandDetector


ROOT_DIR = Path(__file__).resolve().parents[1]
DATASET_PATH = ROOT_DIR / "dataset" / "gestures.csv"
FEATURE_COLUMNS = [f"f{index}" for index in range(63)]
CSV_COLUMNS = [*FEATURE_COLUMNS, "label"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Capture WaveCode gesture samples into dataset/gestures.csv")
    parser.add_argument("--camera-index", type=int, default=0, help="OpenCV camera index to use")
    parser.add_argument(
        "--output",
        type=Path,
        default=DATASET_PATH,
        help="Output CSV path. Defaults to dataset/gestures.csv",
    )
    return parser.parse_args()


def ensure_dataset_header(output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.exists() and output_path.stat().st_size > 0:
        return

    with output_path.open("w", newline="") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=CSV_COLUMNS)
        writer.writeheader()


def load_label_counts(output_path: Path) -> Counter[str]:
    if not output_path.exists() or output_path.stat().st_size == 0:
        return Counter()

    with output_path.open("r", newline="") as input_file:
        reader = csv.DictReader(input_file)
        return Counter(row["label"] for row in reader if row.get("label"))


def append_sample(output_path: Path, label: str, flattened_landmarks: list[float]) -> None:
    row = {column: value for column, value in zip(FEATURE_COLUMNS, flattened_landmarks, strict=True)}
    row["label"] = label

    with output_path.open("a", newline="") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=CSV_COLUMNS)
        writer.writerow(row)


def draw_overlay(
    frame: np.ndarray,
    *,
    selected_label: str,
    status_text: str,
    saved_counts: Counter[str],
    session_saved: int,
) -> None:
    lines = [
        f"Label: {selected_label}",
        f"Status: {status_text}",
        f"Session saved: {session_saved}",
        "Controls: 1-5 select label | SPACE save | Q quit",
        "Counts: " + " | ".join(f"{label}={saved_counts.get(label, 0)}" for label in GESTURE_LABELS),
    ]

    y = 30
    for line in lines:
        cv2.putText(
            frame,
            line,
            (16, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2,
            cv2.LINE_AA,
        )
        y += 28


def main() -> None:
    args = parse_args()
    output_path = args.output.resolve()
    ensure_dataset_header(output_path)

    saved_counts = load_label_counts(output_path)
    selected_label_index = 0
    selected_label = GESTURE_LABELS[selected_label_index]
    session_saved = 0
    detector = MediaPipeHandDetector()
    capture = cv2.VideoCapture(args.camera_index)

    if not capture.isOpened():
        detector.close()
        raise RuntimeError(f"Could not open camera index {args.camera_index}.")

    print(f"Saving samples to {output_path}")
    print("Controls:")
    print("  1-5  Select gesture label")
    print("  SPACE Save current detected hand landmarks")
    print("  q    Quit")
    print(f"Labels: {', '.join(f'{index + 1}:{label}' for index, label in enumerate(GESTURE_LABELS))}")

    last_flattened_landmarks: list[float] | None = None
    status_text = "No hand detected"

    try:
        while True:
            success, frame = capture.read()
            if not success:
                status_text = "Camera read failed"
                display_frame = frame if frame is not None else None
            else:
                display_frame = frame.copy()
                detection = detector.detect(frame)
                if detection.landmarks is None:
                    last_flattened_landmarks = None
                    status_text = "No hand detected"
                else:
                    last_flattened_landmarks = detection.landmarks.reshape(-1).astype(float).tolist()
                    status_text = "Hand detected"

            if display_frame is None:
                display_frame = np.full((480, 640, 3), 255, dtype=np.uint8)

            draw_overlay(
                display_frame,
                selected_label=selected_label,
                status_text=status_text,
                saved_counts=saved_counts,
                session_saved=session_saved,
            )

            cv2.imshow("WaveCode Dataset Capture", display_frame)
            key = cv2.waitKey(1) & 0xFF

            if key == ord("q"):
                break

            if key in (ord("1"), ord("2"), ord("3"), ord("4"), ord("5")):
                selected_label_index = key - ord("1")
                selected_label = GESTURE_LABELS[selected_label_index]
                status_text = f"Selected label: {selected_label}"
                continue

            if key == ord(" "):
                if last_flattened_landmarks is None:
                    status_text = "Cannot save: no hand detected"
                    continue

                append_sample(output_path, selected_label, last_flattened_landmarks)
                saved_counts[selected_label] += 1
                session_saved += 1
                status_text = f"Saved sample for {selected_label}"
    finally:
        capture.release()
        detector.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
