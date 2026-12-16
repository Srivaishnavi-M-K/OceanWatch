
from ultralytics import YOLO
from PIL import Image
import numpy as np
import os


MODEL_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "best.pt"
)


def load_model():
    """Load the trained YOLOv8 model."""

    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            "best.pt not found. Download your trained model "
            "from Google Colab and place it in the project folder."
        )

    return YOLO(MODEL_PATH)


def detect_objects(model, uploaded_image, confidence=0.25):
    """Detect marine debris in an uploaded image."""

    image = Image.open(uploaded_image).convert("RGB")

    image_array = np.array(image)

    results = model.predict(
        source=image_array,
        conf=confidence,
        verbose=False
    )

    result = results[0]

    annotated_image = Image.fromarray(
        result.plot()[..., ::-1]
    )

    detections = []

    for box in result.boxes:
        class_id = int(box.cls[0])
        class_name = model.names[class_id]
        score = float(box.conf[0])

        detections.append({
            "class": class_name,
            "confidence": round(score, 4)
        })

    return annotated_image, detections
