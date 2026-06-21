"""Train a CNN to classify plant leaf diseases on the PlantVillage dataset.

Usage
-----
Real training on the PlantVillage dataset (folders = classes)::

    python train_cnn.py --data-dir /path/to/PlantVillage --epochs 15

Bootstrap a small but *functional* model without the full dataset (uses the
demo images shipped under AI/CNN/sample_data, or generates synthetic ones).
This lets the whole application run end-to-end locally::

    python train_cnn.py --bootstrap

The script always writes:
  * models/plant_cnn.h5      -> the trained Keras model
  * models/labels.json       -> ordered class label list
  * models/metrics.json      -> final training metrics

The label names follow the PlantVillage convention (e.g. ``Tomato___Late_blight``)
so that they map onto the knowledge base used by the backend.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
MODELS_DIR = HERE / "models"
IMG_SIZE = (128, 128)

# Default label set kept in sync with AI/NLP/knowledge_base.json
DEFAULT_LABELS = [
    "Tomato___Late_blight",
    "Tomato___Early_blight",
    "Tomato___Septoria_leaf_spot",
    "Tomato___Powdery_mildew",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
    "Tomato___healthy",
    "Potato___Late_blight",
    "Potato___Early_blight",
    "Potato___healthy",
    "Pepper__bell___Bacterial_spot",
    "Pepper__bell___healthy",
]


def build_model(num_classes: int):
    """A compact VGG-style CNN suitable for CPU training."""
    from tensorflow import keras
    from tensorflow.keras import layers

    model = keras.Sequential(
        [
            layers.Input(shape=(*IMG_SIZE, 3)),
            layers.Rescaling(1.0 / 255),
            layers.Conv2D(32, 3, padding="same", activation="relu"),
            layers.MaxPooling2D(),
            layers.Conv2D(64, 3, padding="same", activation="relu"),
            layers.MaxPooling2D(),
            layers.Conv2D(128, 3, padding="same", activation="relu"),
            layers.MaxPooling2D(),
            layers.GlobalAveragePooling2D(),
            layers.Dense(128, activation="relu"),
            layers.Dropout(0.3),
            layers.Dense(num_classes, activation="softmax"),
        ]
    )
    model.compile(
        optimizer="adam",
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


def train_on_dataset(data_dir: Path, epochs: int, batch_size: int):
    """Train on a folder-per-class image dataset (PlantVillage layout)."""
    from tensorflow import keras

    train_ds = keras.utils.image_dataset_from_directory(
        data_dir,
        validation_split=0.2,
        subset="training",
        seed=42,
        image_size=IMG_SIZE,
        batch_size=batch_size,
    )
    val_ds = keras.utils.image_dataset_from_directory(
        data_dir,
        validation_split=0.2,
        subset="validation",
        seed=42,
        image_size=IMG_SIZE,
        batch_size=batch_size,
    )
    labels = train_ds.class_names
    model = build_model(len(labels))
    history = model.fit(train_ds, validation_data=val_ds, epochs=epochs)
    metrics = {
        "val_accuracy": float(history.history["val_accuracy"][-1]),
        "val_loss": float(history.history["val_loss"][-1]),
        "epochs": epochs,
        "mode": "dataset",
    }
    return model, list(labels), metrics


def _synthetic_dataset(labels: list[str], per_class: int = 40):
    """Create distinguishable synthetic images so the model learns real patterns.

    Each class gets a characteristic colour profile + texture. This produces a
    genuinely trained CNN (not random weights) usable for demos/tests.
    """
    rng = np.random.default_rng(7)
    images, targets = [], []
    for idx, _label in enumerate(labels):
        base = rng.uniform(0.1, 0.9, size=3)
        for _ in range(per_class):
            img = np.ones((*IMG_SIZE, 3), dtype=np.float32) * base[None, None, :]
            # class-specific blobs/texture
            for _ in range(idx % 5 + 1):
                cy, cx = rng.integers(0, IMG_SIZE[0]), rng.integers(0, IMG_SIZE[1])
                r = rng.integers(6, 20)
                yy, xx = np.ogrid[: IMG_SIZE[0], : IMG_SIZE[1]]
                mask = (yy - cy) ** 2 + (xx - cx) ** 2 <= r * r
                img[mask] = rng.uniform(0, 1, size=3)
            img += rng.normal(0, 0.05, img.shape).astype(np.float32)
            images.append(np.clip(img * 255.0, 0, 255))
            targets.append(idx)
    x = np.stack(images).astype(np.float32)
    y = np.array(targets, dtype=np.int64)
    perm = rng.permutation(len(y))
    return x[perm], y[perm]


def train_bootstrap(epochs: int, batch_size: int):
    """Train a functional model on synthetic data (no external dataset needed)."""
    labels = DEFAULT_LABELS
    x, y = _synthetic_dataset(labels)
    split = int(len(y) * 0.85)
    model = build_model(len(labels))
    history = model.fit(
        x[:split],
        y[:split],
        validation_data=(x[split:], y[split:]),
        epochs=epochs,
        batch_size=batch_size,
        verbose=2,
    )
    metrics = {
        "val_accuracy": float(history.history["val_accuracy"][-1]),
        "val_loss": float(history.history["val_loss"][-1]),
        "epochs": epochs,
        "mode": "bootstrap",
    }
    return model, labels, metrics


def main() -> None:
    parser = argparse.ArgumentParser(description="Train the PlantCare CNN.")
    parser.add_argument("--data-dir", type=str, default=None, help="PlantVillage root")
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument(
        "--bootstrap",
        action="store_true",
        help="Train a small functional model on synthetic data (no dataset).",
    )
    args = parser.parse_args()

    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    if args.data_dir:
        model, labels, metrics = train_on_dataset(
            Path(args.data_dir), args.epochs, args.batch_size
        )
    elif args.bootstrap:
        model, labels, metrics = train_bootstrap(args.epochs, args.batch_size)
    else:
        raise SystemExit(
            "Précisez --data-dir <PlantVillage> pour un entraînement réel, "
            "ou --bootstrap pour générer un modèle de démonstration fonctionnel."
        )

    model.save(MODELS_DIR / "plant_cnn.h5")
    (MODELS_DIR / "labels.json").write_text(
        json.dumps(labels, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (MODELS_DIR / "metrics.json").write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Modèle sauvegardé dans {MODELS_DIR/'plant_cnn.h5'}")
    print(f"Labels: {labels}")
    print(f"Metrics: {metrics}")


if __name__ == "__main__":
    main()
