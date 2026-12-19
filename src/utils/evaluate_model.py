"""Evaluate the trained AgroVision AI MobileNetV2 model on the validation split.

Outputs (saved under ``reports/``):
- ``classification_report.csv``: per-class precision, recall, F1-score, and support
- ``confusion_matrix.png``: annotated heatmap image (rendered with Pillow)
- ``evaluation_summary.json``: overall metrics, top confused pairs, poor-recall
  classes, class-imbalance notes, and real-world disclaimer
"""

import json
from pathlib import Path
from typing import Dict, List

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_recall_fscore_support,
)
import tensorflow as tf

BASE_DIR = Path(__file__).resolve().parents[2]
MODEL_PATH = BASE_DIR / "models" / "agrovision_best.keras"
CLASS_NAMES_PATH = BASE_DIR / "models" / "class_names.json"
VAL_DIR = BASE_DIR / "data" / "processed" / "validation"
REPORTS_DIR = BASE_DIR / "reports"
IMAGE_SIZE = (224, 224)
BATCH_SIZE = 32


def _short_label(class_name: str, max_len: int = 24) -> str:
    cleaned = class_name.replace("___", " ").replace("__", " ").replace("_", " ")
    if len(cleaned) <= max_len:
        return cleaned
    return cleaned[: max_len - 1] + "…"


def _save_confusion_matrix_png(
    cm: np.ndarray,
    class_names: List[str],
    output_path: Path,
) -> None:
    """Render an annotated confusion matrix heatmap using Pillow."""
    n = len(class_names)
    cell = 52
    left_margin = 215
    top_margin = 165
    right_margin = 35
    bottom_margin = 45

    width = left_margin + n * cell + right_margin
    height = top_margin + n * cell + bottom_margin

    img = Image.new("RGB", (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    try:
        font = ImageFont.truetype("arial.ttf", 12)
        font_bold = ImageFont.truetype("arialbd.ttf", 14)
        title_font = ImageFont.truetype("arialbd.ttf", 20)
    except OSError:
        font = ImageFont.load_default()
        font_bold = font
        title_font = font

    draw.text(
        (20, 18),
        "AgroVision AI — Validation Confusion Matrix (PlantVillage Split)",
        fill=(26, 46, 34),
        font=title_font,
    )
    draw.text(
        (20, 46),
        "Rows = True Class | Columns = Predicted Class | Color scaled per row (recall)",
        fill=(64, 87, 70),
        font=font,
    )

    row_sums = cm.sum(axis=1, keepdims=True)
    norm = np.divide(cm, np.maximum(row_sums, 1), dtype=np.float64)

    for r in range(n):
        row_label = _short_label(class_names[r], 28)
        y0 = top_margin + r * cell
        draw.text((12, y0 + cell // 2 - 7), row_label, fill=(26, 46, 34), font=font)

        for c in range(n):
            x0 = left_margin + c * cell
            val = int(cm[r, c])
            ratio = float(norm[r, c])

            if r == c:
                # Diagonal: white -> rich agricultural green
                red = int(240 - 217 * ratio)
                green = int(248 - 141 * ratio)
                blue = int(240 - 182 * ratio)
            else:
                # Off-diagonal errors: white -> warm amber/coral
                red = int(252 - 58 * ratio)
                green = int(250 - 165 * ratio)
                blue = int(248 - 220 * ratio)

            draw.rectangle(
                [x0, y0, x0 + cell - 1, y0 + cell - 1],
                fill=(red, green, blue),
                outline=(220, 230, 220),
            )
            if val > 0:
                text_color = (255, 255, 255) if ratio > 0.55 else (26, 46, 34)
                txt = str(val)
                draw.text((x0 + 8, y0 + cell // 2 - 7), txt, fill=text_color, font=font_bold if r == c else font)

    # Column labels rotated 90 degrees for readability
    for c in range(n):
        col_label = _short_label(class_names[c], 20)
        label_img = Image.new("RGBA", (140, 24), (255, 255, 255, 0))
        ldraw = ImageDraw.Draw(label_img)
        ldraw.text((0, 4), col_label, fill=(26, 46, 34), font=font)
        rotated = label_img.rotate(60, expand=True)
        px = left_margin + c * cell + cell // 4 - 12
        py = top_margin - rotated.height - 6
        img.paste(rotated, (max(0, px), max(68, py)), rotated)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path)


def evaluate() -> Dict:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model file not found: {MODEL_PATH}")
    if not CLASS_NAMES_PATH.exists():
        raise FileNotFoundError(f"Class names file not found: {CLASS_NAMES_PATH}")
    if not VAL_DIR.exists():
        raise FileNotFoundError(f"Validation directory not found: {VAL_DIR}")

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    with open(CLASS_NAMES_PATH, "r", encoding="utf-8") as fh:
        class_names: List[str] = json.load(fh)

    model = tf.keras.models.load_model(MODEL_PATH, compile=False)

    val_ds = tf.keras.utils.image_dataset_from_directory(
        VAL_DIR,
        image_size=IMAGE_SIZE,
        batch_size=BATCH_SIZE,
        label_mode="int",
        shuffle=False,
    )

    if val_ds.class_names != class_names:
        raise ValueError(
            "Validation directory class order does not match models/class_names.json."
        )

    y_true_batches = []
    y_pred_batches = []
    max_conf_batches = []

    for images, labels in val_ds:
        preprocessed = tf.keras.applications.mobilenet_v2.preprocess_input(images)
        probs = model.predict(preprocessed, verbose=0)
        y_true_batches.append(labels.numpy())
        y_pred_batches.append(np.argmax(probs, axis=1))
        max_conf_batches.append(np.max(probs, axis=1))

    y_true = np.concatenate(y_true_batches)
    y_pred = np.concatenate(y_pred_batches)
    max_conf = np.concatenate(max_conf_batches)

    overall_accuracy = float(accuracy_score(y_true, y_pred))
    macro_p, macro_r, macro_f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average="macro", zero_division=0
    )
    weighted_p, weighted_r, weighted_f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average="weighted", zero_division=0
    )

    report_dict = classification_report(
        y_true,
        y_pred,
        target_names=class_names,
        output_dict=True,
        zero_division=0,
    )

    per_class_rows = []
    for cls_name in class_names:
        entry = report_dict[cls_name]
        per_class_rows.append(
            {
                "class_name": cls_name,
                "precision": round(float(entry["precision"]), 4),
                "recall": round(float(entry["recall"]), 4),
                "f1_score": round(float(entry["f1-score"]), 4),
                "support": int(entry["support"]),
            }
        )

    report_df = pd.DataFrame(per_class_rows)
    csv_path = REPORTS_DIR / "classification_report.csv"
    report_df.to_csv(csv_path, index=False, encoding="utf-8")

    cm = confusion_matrix(y_true, y_pred, labels=list(range(len(class_names))))
    cm_path = REPORTS_DIR / "confusion_matrix.png"
    _save_confusion_matrix_png(cm, class_names, cm_path)

    # Identify top confused pairs (off-diagonal)
    confused_pairs = []
    for r in range(len(class_names)):
        for c in range(len(class_names)):
            if r != c and cm[r, c] > 0:
                confused_pairs.append(
                    {
                        "true_class": class_names[r],
                        "predicted_class": class_names[c],
                        "count": int(cm[r, c]),
                    }
                )
    confused_pairs.sort(key=lambda item: item["count"], reverse=True)

    lowest_recall = sorted(per_class_rows, key=lambda r: r["recall"])[:5]

    summary = {
        "model_path": str(MODEL_PATH.relative_to(BASE_DIR)),
        "validation_dir": str(VAL_DIR.relative_to(BASE_DIR)),
        "total_validation_images": int(len(y_true)),
        "num_classes": len(class_names),
        "overall_accuracy": round(overall_accuracy, 4),
        "macro_precision": round(float(macro_p), 4),
        "macro_recall": round(float(macro_r), 4),
        "macro_f1": round(float(macro_f1), 4),
        "weighted_precision": round(float(weighted_p), 4),
        "weighted_recall": round(float(weighted_r), 4),
        "weighted_f1": round(float(weighted_f1), 4),
        "mean_predicted_confidence": round(float(np.mean(max_conf)), 4),
        "lowest_recall_classes": lowest_recall,
        "top_confused_pairs": confused_pairs[:10],
        "preprocessing_note": (
            "Evaluation uses tf.keras.utils.image_dataset_from_directory (bilinear resize) "
            "+ mobilenet_v2.preprocess_input, matching train_model.py. "
            "src/utils/predictor.py uses PIL Image.resize (default bicubic) + mobilenet_v2.preprocess_input, "
            "which may cause slight score differences on borderline images."
        ),
        "disclaimer": (
            "Metrics reflect performance on the held-out PlantVillage validation split only. "
            "They must not be interpreted as real-world field accuracy, where lighting, "
            "backgrounds, occlusion, camera quality, and disease severity vary widely."
        ),
    }

    json_path = REPORTS_DIR / "evaluation_summary.json"
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)

    print(f"Validation images evaluated: {len(y_true)}")
    print(f"Overall accuracy: {overall_accuracy * 100:.2f}%")
    print(f"Macro F1: {macro_f1:.4f} | Weighted F1: {weighted_f1:.4f}")
    print(f"Saved: {csv_path}")
    print(f"Saved: {cm_path}")
    print(f"Saved: {json_path}")
    return summary


if __name__ == "__main__":
    evaluate()
