
from pathlib import Path
from functools import lru_cache

import numpy as np
from ultralytics import YOLO


# YOLO model location
BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "waste_detector_best.pt"


@lru_cache(maxsize=1)
def load_yolo_model():
    """Load YOLO model once and reuse it."""

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"YOLO model not found: {MODEL_PATH}"
        )

    return YOLO(str(MODEL_PATH))


def detect_multiple_waste(image, confidence=0.25):
    """
    Detect multiple waste objects in one image.

    Returns:
        annotated_image: Image with bounding boxes
        detections: List of detected waste objects
    """

    model = load_yolo_model()

    # Convert image to RGB NumPy array
    image_array = np.array(image.convert("RGB"))

    # Run object detection
    results = model.predict(
        source=image_array,
        conf=confidence,
        verbose=False
    )

    result = results[0]

    # Get annotated image
    annotated_image = result.plot()
    annotated_image = annotated_image[:, :, ::-1].copy()

    detections = []

    if result.boxes is not None:
        for box in result.boxes:
            class_id = int(box.cls.item())
            score = float(box.conf.item())

            detections.append({
                "class": model.names[class_id],
                "confidence": round(score * 100, 2),
                "box": [
                    round(float(value), 2)
                    for value in box.xyxy[0].tolist()
                ]
            })

    return annotated_image, detections
