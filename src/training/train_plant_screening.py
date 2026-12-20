"""Train a 3-class plant screening MobileNetV2 model:
    0: leaf_only     (single close-up leaves — PlantVillage)
    1: whole_plant   (whole plants, stems, branches, fruits + foliage)
    2: non_plant     (Imagenette + additional non-plant uploads such as
                      certificates, documents, people, animals, buildings,
                      vehicles, food without foliage, everyday objects)

Original binary dataset and model are NOT modified or overwritten:
    - Existing leaf source:     data/screening/dataset/train/leaf/
    - Existing non-leaf source: data/screening/dataset/train/non_leaf/
    - New whole-plant source:   data/screening/additional/plant/
    - New non-plant source:     data/screening/additional/non_plant/
    - Optional independent test set (never used in training or val):
        data/screening/additional/test/
            leaf_only/
            whole_plant/
            non_plant/

Outputs saved separately:
    - models/plant_screening_model.keras
    - models/plant_screening_class_names.json
    - reports/plant_screening_history.json
    - reports/plant_screening_evaluation.json
    - reports/plant_screening_confusion_matrix.png
"""

import argparse
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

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
EXISTING_TRAIN_DIR = BASE_DIR / "data" / "screening" / "dataset" / "train"
ADDITIONAL_DIR = BASE_DIR / "data" / "screening" / "additional"
INDEPENDENT_TEST_DIR = ADDITIONAL_DIR / "test"

MODEL_OUTPUT_PATH = BASE_DIR / "models" / "plant_screening_model.keras"
CLASS_NAMES_OUTPUT_PATH = BASE_DIR / "models" / "plant_screening_class_names.json"
REPORTS_DIR = BASE_DIR / "reports"
HISTORY_OUTPUT_PATH = REPORTS_DIR / "plant_screening_history.json"
EVAL_OUTPUT_PATH = REPORTS_DIR / "plant_screening_evaluation.json"
CM_OUTPUT_PATH = REPORTS_DIR / "plant_screening_confusion_matrix.png"

CLASS_NAMES = ["leaf_only", "whole_plant", "non_plant"]
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
IMAGE_SIZE = (224, 224)
DEFAULT_SEED = 42


def _collect_valid_images(folder: Path, label_index: int) -> Tuple[List[str], List[int], Dict]:
    """Validate every image under ``folder`` and exclude corrupted/unreadable files."""
    if not folder.exists():
        return [], [], {"exists": False, "total_files": 0, "valid_images": 0, "invalid_images": 0}

    valid_paths: List[str] = []
    labels: List[int] = []
    total_files = 0
    invalid_images = 0

    for path in sorted(folder.rglob("*")):
        if not path.is_file():
            continue
        total_files += 1
        if path.suffix.lower() not in ALLOWED_EXTENSIONS:
            invalid_images += 1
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
        except (UnidentifiedImageError, OSError, SyntaxError, ValueError):
            invalid_images += 1

    return valid_paths, labels, {
        "exists": True,
        "total_files": total_files,
        "valid_images": len(valid_paths),
        "invalid_images": invalid_images,
    }


def collect_screening_dataset(
    leaf_dir: Path = EXISTING_TRAIN_DIR / "leaf",
    whole_plant_dir: Path = ADDITIONAL_DIR / "plant",
    non_leaf_dir: Path = EXISTING_TRAIN_DIR / "non_leaf",
    extra_non_plant_dir: Path = ADDITIONAL_DIR / "non_plant",
) -> Tuple[List[str], List[int], Dict]:
    """Collect and validate images for all 3 classes without modifying source folders."""
    sources = [
        ("leaf_only", 0, [leaf_dir]),
        ("whole_plant", 1, [whole_plant_dir]),
        ("non_plant", 2, [non_leaf_dir, extra_non_plant_dir]),
    ]

    all_paths: List[str] = []
    all_labels: List[int] = []
    stats_by_class: Dict[str, Dict] = {}

    for cls_name, idx, folders in sources:
        cls_valid = 0
        cls_invalid = 0
        source_details = {}
        for folder in folders:
            paths, labels, info = _collect_valid_images(folder, idx)
            all_paths.extend(paths)
            all_labels.extend(labels)
            cls_valid += info["valid_images"]
            cls_invalid += info["invalid_images"]
            source_details[str(folder.relative_to(BASE_DIR)) if folder.is_relative_to(BASE_DIR) else str(folder)] = info
        stats_by_class[cls_name] = {
            "valid_images": cls_valid,
            "invalid_images": cls_invalid,
            "sources": source_details,
        }

    return all_paths, all_labels, {
        "counts_by_class": stats_by_class,
        "total_valid": len(all_paths),
    }


def _load_and_preprocess(path: tf.Tensor, label: tf.Tensor):
    raw = tf.io.read_file(path)
    image = tf.io.decode_image(raw, channels=3, expand_animations=False)
    image.set_shape([None, None, 3])
    image = tf.image.resize(image, IMAGE_SIZE, method=tf.image.ResizeMethod.BILINEAR)
    image = tf.cast(image, tf.float32)
    image = tf.keras.applications.mobilenet_v2.preprocess_input(image)
    return image, tf.cast(label, tf.int32)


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


def build_plant_screening_model(
    dropout_rate: float = 0.3,
    learning_rate: float = 1e-3,
) -> Tuple[tf.keras.Model, bool]:
    """Build a 3-class MobileNetV2 screening model. Returns ``(model, used_imagenet_weights)``."""
    augmentation = tf.keras.Sequential(
        [
            tf.keras.layers.RandomFlip("horizontal"),
            tf.keras.layers.RandomRotation(0.15),
            tf.keras.layers.RandomZoom(0.15),
            tf.keras.layers.RandomContrast(0.15),
        ],
        name="plant_screening_augmentation",
    )

    used_imagenet = True
    try:
        base_model = tf.keras.applications.MobileNetV2(
            input_shape=(224, 224, 3),
            include_top=False,
            weights="imagenet",
        )
    except Exception as exc:
        used_imagenet = False
        print(
            "WARNING: Could not load ImageNet pretrained weights; initializing MobileNetV2 "
            f"with random weights. Reason: {exc}"
        )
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
    outputs = tf.keras.layers.Dense(len(CLASS_NAMES), activation="softmax", name="screening_probs")(x)

    model = tf.keras.Model(inputs=inputs, outputs=outputs, name="agrovision_plant_screening_3class")
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=learning_rate),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model, used_imagenet


def _save_confusion_matrix_png(cm: np.ndarray, output_path: Path, title_suffix: str = "Validation Split") -> None:
    """Render a 3x3 confusion matrix PNG using Pillow."""
    n = len(CLASS_NAMES)
    cell = 115
    left, top, right, bottom = 155, 125, 35, 50
    width = left + n * cell + right
    height = top + n * cell + bottom

    img = Image.new("RGB", (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    try:
        title_font = ImageFont.truetype("arialbd.ttf", 18)
        bold_font = ImageFont.truetype("arialbd.ttf", 20)
        font = ImageFont.truetype("arial.ttf", 13)
    except OSError:
        title_font = bold_font = font = ImageFont.load_default()

    draw.text((20, 18), f"3-Class Plant Screening Confusion Matrix", fill=(26, 46, 34), font=title_font)
    draw.text((20, 44), f"{title_suffix} | Rows: True, Columns: Predicted", fill=(64, 87, 70), font=font)

    row_sums = cm.sum(axis=1, keepdims=True)
    norm = np.divide(cm, np.maximum(row_sums, 1), dtype=np.float64)

    for c, name in enumerate(CLASS_NAMES):
        draw.text((left + c * cell + 16, top - 26), name, fill=(26, 46, 34), font=font)

    for r, name in enumerate(CLASS_NAMES):
        y0 = top + r * cell
        draw.text((18, y0 + cell // 2 - 8), name, fill=(26, 46, 34), font=font)
        for c in range(n):
            x0 = left + c * cell
            val = int(cm[r, c])
            ratio = float(norm[r, c])
            if r == c:
                fill = (int(240 - 217 * ratio), int(248 - 141 * ratio), int(240 - 182 * ratio))
            else:
                fill = (int(252 - 58 * ratio), int(250 - 165 * ratio), int(248 - 220 * ratio))
            draw.rectangle([x0, y0, x0 + cell - 1, y0 + cell - 1], fill=fill, outline=(210, 224, 210))
            txt_color = (255, 255, 255) if ratio > 0.55 else (26, 46, 34)
            draw.text((x0 + 28, y0 + cell // 2 - 14), str(val), fill=txt_color, font=bold_font)
            draw.text((x0 + 28, y0 + cell // 2 + 14), f"({ratio * 100:.1f}%)", fill=txt_color, font=font)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path)


def _evaluate_predictions(y_true: np.ndarray, probs: np.ndarray) -> Dict:
    """Compute per-class metrics, confusion matrix, and threshold trade-offs."""
    y_pred = np.argmax(probs, axis=1)
    acc = float(accuracy_score(y_true, y_pred))
    macro_p, macro_r, macro_f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average="macro", zero_division=0
    )
    cls_report = classification_report(
        y_true,
        y_pred,
        labels=[0, 1, 2],
        target_names=CLASS_NAMES,
        output_dict=True,
        zero_division=0,
    )
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1, 2])

    threshold_analysis = {}
    for thresh in (0.60, 0.70, 0.80, 0.90):
        p_leaf = probs[:, 0]
        p_whole = probs[:, 1]
        p_non = probs[:, 2]

        pred_non = (p_non >= thresh) & (p_non > p_leaf) & (p_non > p_whole)
        pred_leaf = (p_leaf >= thresh) & (p_leaf > p_non) & (p_leaf >= p_whole)
        pred_whole = (p_whole >= thresh) & (p_whole > p_non) & (p_whole > p_leaf)
        accepted_plant = pred_leaf | pred_whole

        def _rate(mask: np.ndarray, cond: np.ndarray) -> Optional[float]:
            if int(np.sum(mask)) == 0:
                return None
            return round(float(np.mean(cond[mask])), 4)

        leaf_mask = y_true == 0
        whole_mask = y_true == 1
        non_mask = y_true == 2

        threshold_analysis[f"{thresh:.2f}"] = {
            "leaf_only_accept_rate": _rate(leaf_mask, accepted_plant),
            "leaf_only_reject_rate": _rate(leaf_mask, pred_non),
            "whole_plant_accept_rate": _rate(whole_mask, accepted_plant),
            "whole_plant_reject_rate": _rate(whole_mask, pred_non),
            "non_plant_reject_rate": _rate(non_mask, pred_non),
            "non_plant_false_accept_rate": _rate(non_mask, accepted_plant),
        }

    return {
        "accuracy": round(acc, 4),
        "macro_precision": round(float(macro_p), 4),
        "macro_recall": round(float(macro_r), 4),
        "macro_f1": round(float(macro_f1), 4),
        "whole_plant_recall": round(float(cls_report["whole_plant"]["recall"]), 4),
        "leaf_only_recall": round(float(cls_report["leaf_only"]["recall"]), 4),
        "non_plant_recall": round(float(cls_report["non_plant"]["recall"]), 4),
        "per_class": {
            cls: {
                "precision": round(float(cls_report[cls]["precision"]), 4),
                "recall": round(float(cls_report[cls]["recall"]), 4),
                "f1_score": round(float(cls_report[cls]["f1-score"]), 4),
                "support": int(cls_report[cls]["support"]),
            }
            for cls in CLASS_NAMES
        },
        "confusion_matrix": {"labels": CLASS_NAMES, "matrix": cm.tolist()},
        "threshold_analysis": threshold_analysis,
        "_cm_array": cm,
    }


def train_and_evaluate(
    epochs: int = 8,
    batch_size: int = 32,
    val_ratio: float = 0.20,
    seed: int = DEFAULT_SEED,
    learning_rate: float = 1e-3,
    dropout_rate: float = 0.3,
) -> Dict:
    tf.keras.utils.set_random_seed(seed)

    print("Scanning and validating 3-class screening dataset...")
    paths, labels, dataset_stats = collect_screening_dataset()
    for cls_name, info in dataset_stats["counts_by_class"].items():
        print(f"  {cls_name}: {info['valid_images']} valid ({info['invalid_images']} invalid/skipped)")

    counts = {cls: dataset_stats["counts_by_class"][cls]["valid_images"] for cls in CLASS_NAMES}
    missing = [cls for cls, cnt in counts.items() if cnt < 20]
    if missing:
        raise ValueError(
            f"Cannot train 3-class model yet: insufficient images for {missing}. "
            f"Add real whole-plant photos under '{ADDITIONAL_DIR / 'plant'}' and "
            f"additional non-plant photos under '{ADDITIONAL_DIR / 'non_plant'}'."
        )

    train_paths, val_paths, train_labels, val_labels = train_test_split(
        paths,
        labels,
        test_size=val_ratio,
        stratify=labels,
        random_state=seed,
    )
    assert len(set(train_paths) & set(val_paths)) == 0, "Data leakage detected!"

    train_counts = {cls: sum(1 for y in train_labels if y == i) for i, cls in enumerate(CLASS_NAMES)}
    val_counts = {cls: sum(1 for y in val_labels if y == i) for i, cls in enumerate(CLASS_NAMES)}
    total_train = len(train_labels)
    class_weights = {
        i: total_train / (len(CLASS_NAMES) * max(1, train_counts[cls]))
        for i, cls in enumerate(CLASS_NAMES)
    }

    print(f"Train split: {train_counts} (total={len(train_paths)})")
    print(f"Val split:   {val_counts} (total={len(val_paths)})")
    print(f"Class weights: { {CLASS_NAMES[i]: round(w, 4) for i, w in class_weights.items()} }")

    train_ds = _make_dataset(train_paths, train_labels, batch_size=batch_size, shuffle=True, seed=seed)
    val_ds = _make_dataset(val_paths, val_labels, batch_size=batch_size, shuffle=False, seed=seed)

    MODEL_OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    with open(CLASS_NAMES_OUTPUT_PATH, "w", encoding="utf-8") as fh:
        json.dump(CLASS_NAMES, fh, indent=4)

    model, used_imagenet = build_plant_screening_model(dropout_rate=dropout_rate, learning_rate=learning_rate)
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

    best_model = tf.keras.models.load_model(MODEL_OUTPUT_PATH, compile=False)
    val_probs = best_model.predict(val_ds, verbose=0)
    val_eval = _evaluate_predictions(np.array(val_labels, dtype=np.int32), val_probs)
    _save_confusion_matrix_png(val_eval.pop("_cm_array"), CM_OUTPUT_PATH, title_suffix="Validation Split")

    # Optional independent test evaluation if images exist under data/screening/additional/test/
    independent_test_eval = None
    test_paths: List[str] = []
    test_labels: List[int] = []
    for idx, cls_name in enumerate(CLASS_NAMES):
        p, lbl, _ = _collect_valid_images(INDEPENDENT_TEST_DIR / cls_name, idx)
        test_paths.extend(p)
        test_labels.extend(lbl)

    if test_paths:
        # Guard against overlap with train/val
        assert len(set(test_paths) & set(train_paths)) == 0, "Independent test overlaps training data!"
        assert len(set(test_paths) & set(val_paths)) == 0, "Independent test overlaps validation data!"
        test_ds = _make_dataset(test_paths, test_labels, batch_size=batch_size, shuffle=False, seed=seed)
        test_probs = best_model.predict(test_ds, verbose=0)
        independent_test_eval = _evaluate_predictions(np.array(test_labels, dtype=np.int32), test_probs)
        independent_test_eval.pop("_cm_array", None)
        independent_test_eval["total_test_images"] = len(test_paths)

    summary = {
        "model_path": str(MODEL_OUTPUT_PATH.relative_to(BASE_DIR)),
        "class_names_path": str(CLASS_NAMES_OUTPUT_PATH.relative_to(BASE_DIR)),
        "class_names": CLASS_NAMES,
        "used_imagenet_weights": used_imagenet,
        "architecture": "MobileNetV2 (frozen base) + GlobalAveragePooling2D + Dropout(0.3) + Dense(3, softmax)",
        "input_shape": [224, 224, 3],
        "seed": seed,
        "epochs_requested": epochs,
        "epochs_completed": len(history_data.get("loss", [])),
        "dataset_stats": dataset_stats,
        "split_counts": {"train": train_counts, "validation": val_counts},
        "class_weights": {CLASS_NAMES[i]: round(w, 4) for i, w in class_weights.items()},
        "validation_evaluation": val_eval,
        "independent_test_evaluation": independent_test_eval,
        "limitations": (
            "Validation metrics reflect only the source datasets provided. "
            "Real-world generalization across unseen crops, lighting, backgrounds, "
            "and non-plant image types must be verified using an independent field test set."
        ),
    }

    with open(EVAL_OUTPUT_PATH, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)

    print("\n===== 3-CLASS PLANT SCREENING EVALUATION =====")
    print(f"Validation Accuracy: {val_eval['accuracy'] * 100:.2f}% | Macro F1: {val_eval['macro_f1']:.4f}")
    print(f"  leaf_only recall:   {val_eval['leaf_only_recall'] * 100:.2f}%")
    print(f"  whole_plant recall: {val_eval['whole_plant_recall'] * 100:.2f}%")
    print(f"  non_plant recall:   {val_eval['non_plant_recall'] * 100:.2f}%")
    if independent_test_eval:
        print(f"Independent Test Accuracy: {independent_test_eval['accuracy'] * 100:.2f}% "
              f"(n={independent_test_eval['total_test_images']})")
    else:
        print("Independent test set: empty (add photos to data/screening/additional/test/ to evaluate).")
    print(f"Saved: {MODEL_OUTPUT_PATH}")
    print(f"Saved: {EVAL_OUTPUT_PATH}")
    print("==============================================")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Train 3-class plant screening model.")
    parser.add_argument("--epochs", type=int, default=8, help="Training epochs (default: 8).")
    parser.add_argument("--batch-size", type=int, default=32, help="Batch size (default: 32).")
    parser.add_argument("--val-ratio", type=float, default=0.20, help="Validation split fraction.")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help="Random seed.")
    args = parser.parse_args()

    train_and_evaluate(
        epochs=args.epochs,
        batch_size=args.batch_size,
        val_ratio=args.val_ratio,
        seed=args.seed,
    )


if __name__ == "__main__":
    main()
