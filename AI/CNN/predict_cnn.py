"""Load the trained CNN and classify a leaf image.

Exposes :func:`predict_image` used by the FastAPI backend, and a CLI::

    python predict_cnn.py path/to/leaf.jpg
"""
from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
MODELS_DIR = HERE / "models"
MODEL_PATH = MODELS_DIR / "plant_cnn.h5"
LABELS_PATH = MODELS_DIR / "labels.json"
IMG_SIZE = (128, 128)


@lru_cache(maxsize=1)
def _load():
    """Lazily load the Keras model + labels once per process."""
    if not MODEL_PATH.exists() or not LABELS_PATH.exists():
        raise FileNotFoundError(
            "Modèle CNN introuvable. Entraînez-le d'abord: "
            "`python AI/CNN/train_cnn.py --bootstrap` "
            "(ou --data-dir <PlantVillage>)."
        )
    from tensorflow import keras

    model = keras.models.load_model(MODEL_PATH)
    labels = json.loads(LABELS_PATH.read_text(encoding="utf-8"))
    return model, labels


def preprocess(image_path: str | Path) -> np.ndarray:
    """Load and resize an image to the model input tensor."""
    from tensorflow import keras

    img = keras.utils.load_img(image_path, target_size=IMG_SIZE)
    arr = keras.utils.img_to_array(img)
    return np.expand_dims(arr, axis=0)


def predict_image(image_path: str | Path, top_k: int = 3) -> dict:
    """Return the predicted label, confidence and top-k probabilities."""
    model, labels = _load()
    batch = preprocess(image_path)
    probs = model.predict(batch, verbose=0)[0]
    order = np.argsort(probs)[::-1]
    best = int(order[0])
    top = [
        {"label": labels[int(i)], "confidence": round(float(probs[int(i)]), 4)}
        for i in order[:top_k]
    ]
    return {
        "label": labels[best],
        "confidence": round(float(probs[best]), 4),
        "top_k": top,
    }


def model_available() -> bool:
    return MODEL_PATH.exists() and LABELS_PATH.exists()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python predict_cnn.py <image_path>")
    result = predict_image(sys.argv[1])
    print(json.dumps(result, ensure_ascii=False, indent=2))
