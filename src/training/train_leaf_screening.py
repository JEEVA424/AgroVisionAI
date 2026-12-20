"""Train a binary Leaf vs Non-Leaf MobileNetV2 image screening model.

Dataset source:
    data/screening/dataset/train/
        leaf/      (PlantVillage leaf images)
        non_leaf/  (Imagenette non-leaf everyday-object images)

Because ``data/screening/dataset/validation/`` is initially empty, this script
validates every image file in ``train/``, excludes corrupted/unreadable images,
and creates a reproducible stratified train/validation split (default 80/20,
seed=42) with zero overlap between splits.

Outputs (saved separately from the 15-class disease model):
    - models/leaf_screening_model.keras
    - models/leaf_screening_class_names.json
    - reports/leaf_screening_history.json
    - reports/leaf_screening_evaluation.json
    - reports/leaf_screening_confusion_matrix.png
"""

import argparse
import json
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont, UnidentifiedImageError
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_recall_fscore_support,
)
from sklearn.model_selection import train_test_split
import tensorflow as tf

BASE_DIR = Path(__file__).resolve().parents[2]
DATASET_TRAIN_DIR = BASE_DIR / "data" / "screening" / "dataset" / "train"
MODEL_OUTPUT_PATH = BASE_DIR / "models" / "leaf_screening_model.keras"
CLASS_NAMES_OUTPUT_PATH = BASE_DIR / "models" / "leaf_screening_class_names.json"
REPORTS_DIR = BASE_DIR / "reports"
HISTORY_OUTPUT_PATH = REPORTS_DIR / "leaf_screening_history.json"
EVAL_OUTPUT_PATH = REPORTS_DIR / "leaf_screening_evaluation.json"
CM_OUTPUT_PATH = REPORTS_DIR / "leaf_screening_confusion_matrix.png"

# Label mapping: 0 = leaf, 1 = non_leaf
# Sigmoid output represents P(non_leaf); P(leaf) = 1.0 - P(non_leaf)
CLASS_NAMES = ["leaf", "non_leaf"]
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
IMAGE_SIZE = (224, 224)
DEFAULT_SEED = 42


def scan_and_validate_images(root_dir: Path) -> Tuple[List[str], List[int], Dict]:
    """Scan class folders, exclude corrupted/unreadable files, return paths & labels."""
    valid_paths: List[str] = []
    labels: List[int] = []
    invalid_files: List[Dict] = []
    counts_by_class: Dict[str, Dict[str, int]] = {}

    for label_index, class_name in enumerate(CLASS_NAMES):
        class_dir = root_dir / class_name
        if not class_dir.exists():
            raise FileNotFoundError(f"Expected class directory not found: {class_dir}")

        total_seen = 0
        valid_count = 0
        invalid_count = 0
        non_image_count = 0

        for path in sorted(class_dir.rglob("*")):
            if not path.is_file():
                continue
            total_seen += 1
            if path.suffix.lower() not in ALLOWED_EXTENSIONS:
                non_image_count += 1
                invalid_files.append({"path": str(path), "reason": "unsupported_extension"})
                continue

            try:
                with Image.open(path) as img:
                    img.verify()
                with Image.open(path) as img:
                    img.load()
                    w, h = img.size
                    if w <= 0 or h <= 0:
                        raise ValueError("zero_dimensions")
                valid_paths.append(str(path))
                labels.append(label_index)
                valid_count += 1
            except (UnidentifiedImageError, OSError, SyntaxError, ValueError) as exc:
                invalid_count += 1
                invalid_files.append({"path": str(path), "reason": str(exc)})

        counts_by_class[class_name] = {
            "total_files": total_seen,
            "valid_images": valid_count,
            "invalid_images": invalid_count,
            "non_image_files": non_image_count,
        }

    stats = {
        "counts_by_class": counts_by_class,
        "total_valid": len(valid_paths),
        "total_invalid": len(invalid_files),
        "invalid_samples": invalid_files[:20],
    }
    return valid_paths, labels, stats


def _load_and_preprocess(path: tf.Tensor, label: tf.Tensor):
    raw = tf.io.read_file(path)
    # decode_image handles JPEG/PNG/BMP/GIF; expand_animations=False returns 3D tensor
    image = tf.io.decode_image(raw, channels=3, expand_animations=False)
    image.set_shape([None, None, 3])
    image = tf.image.resize(image, IMAGE_SIZE, method=tf.image.ResizeMethod.BILINEAR)
    image = tf.cast(image, tf.float32)
    image = tf.keras.applications.mobilenet_v2.preprocess_input(image)
    return image, tf.cast(label, tf.float32)


def _make_dataset(
    paths: List[str],
    labels: List[int],
    batch_size: int,
    shuffle: bool,
    seed: int,
) -> tf.data.Dataset:
    ds = tf.data.Dataset.from_tensor_slices((paths, labels))
    if shuffle:
        ds = ds.shuffle(buffer_size=len(paths), seed=seed, reshuffle_each_iteration=True)
    ds = ds.map(_load_and_preprocess, num_parallel_calls=tf.data.AUTOTUNE)
    ds = ds.batch(batch_size).prefetch(tf.data.AUTOTUNE)
    return ds


def build_screening_model(dropout_rate: float = 0.3, learning_rate: float = 1e-3) -> tf.keras.Model:
    """Build a frozen MobileNetV2 binary classifier for leaf vs non-leaf screening."""
    augmentation = tf.keras.Sequential(
        [
            tf.keras.layers.RandomFlip("horizontal"),
            tf.keras.layers.RandomRotation(0.1),
            tf.keras.layers.RandomZoom(0.1),
        ],
        name="screening_augmentation",
    )

    try:
        base_model = tf.keras.applications.MobileNetV2(
            input_shape=(224, 224, 3),
            include_top=False,
            weights="imagenet",
        )
    except Exception:
        # Fallback if ImageNet weights cannot be downloaded in an offline environment
        print("WARNING: Could not load ImageNet weights; initializing MobileNetV2 with random weights.")
        base_model = tf.keras.applications.MobileNetV2(
            input_shape=(224, 224, 3),
            include_top=False,
            weights=None,
        )

    base_model.trainable = False

    inputs = tf.keras.Input(shape=(224, 224, 3), name="image_input")
    x = augmentation(inputs)
    x = base_model(x, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D(name="global_avg_pool")(x)
    x = tf.keras.layers.Dropout(dropout_rate, name="dropout")(x)
    outputs = tf.keras.layers.Dense(1, activation="sigmoid", name="non_leaf_prob")(x)

    model = tf.keras.Model(inputs=inputs, outputs=outputs, name="agrovision_leaf_screening")
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=learning_rate),
        loss="binary_crossentropy",
        metrics=[
            "accuracy",
            tf.keras.metrics.Precision(name="precision"),
            tf.keras.metrics.Recall(name="recall"),
        ],
    )
    return model


def _save_confusion_matrix_png(cm: np.ndarray, output_path: Path) -> None:
    """Render a clean 2x2 binary confusion matrix PNG using Pillow."""
    cell = 130
    left, top, right, bottom = 140, 120, 40, 60
    width = left + 2 * cell + right
    height = top + 2 * cell + bottom

    img = Image.new("RGB", (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    try:
        title_font = ImageFont.truetype("arialbd.ttf", 18)
        bold_font = ImageFont.truetype("arialbd.ttf", 22)
        font = ImageFont.truetype("arial.ttf", 13)
    except OSError:
        title_font = bold_font = font = ImageFont.load_default()

    draw.text((20, 18), "Leaf vs Non-Leaf Confusion Matrix", fill=(26, 46, 34), font=title_font)
    draw.text((20, 44), "Validation Split | Rows: True, Columns: Predicted", fill=(64, 87, 70), font=font)

    row_sums = cm.sum(axis=1, keepdims=True)
    norm = np.divide(cm, np.maximum(row_sums, 1), dtype=np.float64)

    for c, name in enumerate(CLASS_NAMES):
        draw.text((left + c * cell + 36, top - 28), f"Pred: {name}", fill=(26, 46, 34), font=font)

    for r, name in enumerate(CLASS_NAMES):
        y0 = top + r * cell
        draw.text((20, y0 + cell // 2 - 8), f"True: {name}", fill=(26, 46, 34), font=font)
        for c in range(2):
            x0 = left + c * cell
            val = int(cm[r, c])
            ratio = float(norm[r, c])
            if r == c:
                fill = (int(240 - 217 * ratio), int(248 - 141 * ratio), int(240 - 182 * ratio))
            else:
                fill = (int(252 - 58 * ratio), int(250 - 165 * ratio), int(248 - 220 * ratio))
            draw.rectangle([x0, y0, x0 + cell - 1, y0 + cell - 1], fill=fill, outline=(210, 224, 210))
            txt_color = (255, 255, 255) if ratio > 0.55 else (26, 46, 34)
            draw.text((x0 + 36, y0 + cell // 2 - 14), str(val), fill=txt_color, font=bold_font)
            draw.text((x0 + 36, y0 + cell // 2 + 16), f"({ratio * 100:.1f}%)", fill=txt_color, font=font)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path)


def _evaluate_thresholds(y_true: np.ndarray, p_non_leaf: np.ndarray) -> Dict:
    """Summarize accept/reject/uncertain behavior at candidate thresholds."""
    p_leaf = 1.0 - p_non_leaf
    results = {}
    for thresh in (0.70, 0.80, 0.90):
        accepted = p_leaf >= thresh
        rejected = p_non_leaf >= thresh
        uncertain = ~(accepted | rejected)

        leaf_mask = y_true == 0
        non_leaf_mask = y_true == 1

        results[f"{thresh:.2f}"] = {
            "leaf_accepted_rate": round(float(np.mean(accepted[leaf_mask])), 4),
            "leaf_rejected_as_non_leaf_rate": round(float(np.mean(rejected[leaf_mask])), 4),
            "leaf_uncertain_rate": round(float(np.mean(uncertain[leaf_mask])), 4),
            "non_leaf_rejected_rate": round(float(np.mean(rejected[non_leaf_mask])), 4),
            "non_leaf_accepted_as_leaf_rate": round(float(np.mean(accepted[non_leaf_mask])), 4),
            "non_leaf_uncertain_rate": round(float(np.mean(uncertain[non_leaf_mask])), 4),
        }
    return results


def train_and_evaluate(
    epochs: int = 5,
    batch_size: int = 32,
    val_ratio: float = 0.20,
    seed: int = DEFAULT_SEED,
    learning_rate: float = 1e-3,
    dropout_rate: float = 0.3,
) -> Dict:
    tf.keras.utils.set_random_seed(seed)

    print("Scanning and validating screening dataset...")
    paths, labels, dataset_stats = scan_and_validate_images(DATASET_TRAIN_DIR)
    print(f"Valid images: {dataset_stats['total_valid']} | Invalid/excluded: {dataset_stats['total_invalid']}")
    for cls_name, info in dataset_stats["counts_by_class"].items():
        print(f"  {cls_name}: {info}")

    # Reproducible stratified split — validation data is NEVER used in training
    train_paths, val_paths, train_labels, val_labels = train_test_split(
        paths,
        labels,
        test_size=val_ratio,
        stratify=labels,
        random_state=seed,
    )

    # Verify zero overlap (no data leakage)
    assert len(set(train_paths) & set(val_paths)) == 0, "Data leakage detected between train and val splits!"

    train_leaf_count = sum(1 for y in train_labels if y == 0)
    train_non_leaf_count = sum(1 for y in train_labels if y == 1)
    val_leaf_count = sum(1 for y in val_labels if y == 0)
    val_non_leaf_count = sum(1 for y in val_labels if y == 1)

    print(f"Train split: leaf={train_leaf_count}, non_leaf={train_non_leaf_count} (total={len(train_paths)})")
    print(f"Val split:   leaf={val_leaf_count}, non_leaf={val_non_leaf_count} (total={len(val_paths)})")

    total_train = len(train_labels)
    class_weights = {
        0: total_train / (2.0 * train_leaf_count),
        1: total_train / (2.0 * train_non_leaf_count),
    }
    print(f"Class weights: leaf={class_weights[0]:.4f}, non_leaf={class_weights[1]:.4f}")

    train_ds = _make_dataset(train_paths, train_labels, batch_size=batch_size, shuffle=True, seed=seed)
    val_ds = _make_dataset(val_paths, val_labels, batch_size=batch_size, shuffle=False, seed=seed)

    MODEL_OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    # Save class label mapping
    with open(CLASS_NAMES_OUTPUT_PATH, "w", encoding="utf-8") as fh:
        json.dump(CLASS_NAMES, fh, indent=4)

    model = build_screening_model(dropout_rate=dropout_rate, learning_rate=learning_rate)
    model.summary()

    callbacks = [
        tf.keras.callbacks.ModelCheckpoint(
            filepath=str(MODEL_OUTPUT_PATH),
            monitor="val_loss",
            save_best_only=True,
            verbose=1,
        ),
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss",
            patience=3,
            restore_best_weights=True,
            verbose=1,
        ),
    ]

    print("\nStarting Leaf vs Non-Leaf training...")
    history = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=epochs,
        class_weight=class_weights,
        callbacks=callbacks,
    )

    history_data = {k: [round(float(v), 5) for v in vals] for k, vals in history.history.items()}
    with open(HISTORY_OUTPUT_PATH, "w", encoding="utf-8") as fh:
        json.dump(history_data, fh, indent=2)

    # Reload best checkpointed model for final validation evaluation
    best_model = tf.keras.models.load_model(MODEL_OUTPUT_PATH, compile=False)
    p_non_leaf = best_model.predict(val_ds, verbose=0).reshape(-1)
    y_true = np.array(val_labels, dtype=np.int32)
    y_pred = (p_non_leaf >= 0.5).astype(np.int32)

    val_accuracy = float(accuracy_score(y_true, y_pred))
    precision_macro, recall_macro, f1_macro, _ = precision_recall_fscore_support(
        y_true, y_pred, average="macro", zero_division=0
    )
    precision_pos, recall_pos, f1_pos, _ = precision_recall_fscore_support(
        y_true, y_pred, pos_label=1, average="binary", zero_division=0
    )
    cls_report = classification_report(
        y_true, y_pred, target_names=CLASS_NAMES, output_dict=True, zero_division=0
    )
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    _save_confusion_matrix_png(cm, CM_OUTPUT_PATH)

    threshold_analysis = _evaluate_thresholds(y_true, p_non_leaf)

    evaluation_summary = {
        "model_path": str(MODEL_OUTPUT_PATH.relative_to(BASE_DIR)),
        "class_names_path": str(CLASS_NAMES_OUTPUT_PATH.relative_to(BASE_DIR)),
        "class_names": CLASS_NAMES,
        "positive_class": "non_leaf (index 1)",
        "architecture": "MobileNetV2 (frozen ImageNet base) + GlobalAveragePooling2D + Dropout(0.3) + Dense(1, sigmoid)",
        "input_shape": [224, 224, 3],
        "seed": seed,
        "epochs_requested": epochs,
        "epochs_completed": len(history_data.get("loss", [])),
        "dataset_stats": dataset_stats,
        "split_counts": {
            "train": {"leaf": train_leaf_count, "non_leaf": train_non_leaf_count, "total": len(train_paths)},
            "validation": {"leaf": val_leaf_count, "non_leaf": val_non_leaf_count, "total": len(val_paths)},
        },
        "class_weights": {"leaf": round(class_weights[0], 4), "non_leaf": round(class_weights[1], 4)},
        "validation_metrics_at_0_5": {
            "accuracy": round(val_accuracy, 4),
            "macro_precision": round(float(precision_macro), 4),
            "macro_recall": round(float(recall_macro), 4),
            "macro_f1": round(float(f1_macro), 4),
            "non_leaf_precision": round(float(precision_pos), 4),
            "non_leaf_recall": round(float(recall_pos), 4),
            "non_leaf_f1": round(float(f1_pos), 4),
            "per_class": {
                cls: {
                    "precision": round(float(cls_report[cls]["precision"]), 4),
                    "recall": round(float(cls_report[cls]["recall"]), 4),
                    "f1_score": round(float(cls_report[cls]["f1-score"]), 4),
                    "support": int(cls_report[cls]["support"]),
                }
                for cls in CLASS_NAMES
            },
        },
        "confusion_matrix": {
            "labels": CLASS_NAMES,
            "matrix": cm.tolist(),
        },
        "threshold_analysis": threshold_analysis,
        "recommended_thresholds": {
            "leaf_accept_threshold": 0.80,
            "non_leaf_reject_threshold": 0.80,
        },
        "limitations": (
            "Non-leaf training data comes from Imagenette (everyday objects) and does not "
            "represent all possible non-leaf uploads (e.g., cartoons, close-up soil, skin, text, "
            "or other plant organs). Leaf data comes from PlantVillage (controlled backgrounds)."
        ),
    }

    with open(EVAL_OUTPUT_PATH, "w", encoding="utf-8") as fh:
        json.dump(evaluation_summary, fh, indent=2)

    print("\n===== LEAF SCREENING EVALUATION (VALIDATION SPLIT) =====")
    print(f"Validation Accuracy: {val_accuracy * 100:.2f}%")
    print(f"Macro Precision: {precision_macro:.4f} | Macro Recall: {recall_macro:.4f} | Macro F1: {f1_macro:.4f}")
    print(f"Confusion Matrix (rows=true [leaf, non_leaf], cols=pred [leaf, non_leaf]):\n{cm}")
    print(f"Saved model: {MODEL_OUTPUT_PATH}")
    print(f"Saved labels: {CLASS_NAMES_OUTPUT_PATH}")
    print(f"Saved history: {HISTORY_OUTPUT_PATH}")
    print(f"Saved evaluation: {EVAL_OUTPUT_PATH}")
    print(f"Saved confusion matrix: {CM_OUTPUT_PATH}")
    print("========================================================")
    return evaluation_summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Train Leaf vs Non-Leaf screening model.")
    parser.add_argument("--epochs", type=int, default=5, help="Number of training epochs (default: 5).")
    parser.add_argument("--batch-size", type=int, default=32, help="Batch size (default: 32).")
    parser.add_argument("--val-ratio", type=float, default=0.20, help="Stratified validation fraction.")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help="Random seed for reproducibility.")
    args = parser.parse_args()

    train_and_evaluate(
        epochs=args.epochs,
        batch_size=args.batch_size,
        val_ratio=args.val_ratio,
        seed=args.seed,
    )


if __name__ == "__main__":
    main()
