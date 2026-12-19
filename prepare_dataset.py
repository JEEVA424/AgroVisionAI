
from pathlib import Path
import random
import shutil
import csv

# ==========================================
# AGROVISION AI - DATASET PREPARATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

SOURCE_DIR = BASE_DIR / "data" / "raw" / "PlantVillage" / "PlantVillage"
OUTPUT_DIR = BASE_DIR / "data" / "processed"

TRAIN_DIR = OUTPUT_DIR / "train"
VAL_DIR = OUTPUT_DIR / "validation"

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp"}

TRAIN_RATIO = 0.80
RANDOM_SEED = 42

random.seed(RANDOM_SEED)


def get_images(folder):
    return [
        file for file in folder.iterdir()
        if file.is_file()
        and file.suffix.lower() in IMAGE_EXTENSIONS
    ]


def prepare_dataset():

    print("\nAGROVISION AI - DATASET PREPARATION")
    print("=" * 55)

    if not SOURCE_DIR.exists():
        raise FileNotFoundError(
            f"Dataset not found: {SOURCE_DIR}"
        )

    class_folders = sorted([
        folder for folder in SOURCE_DIR.iterdir()
        if folder.is_dir() and get_images(folder)
    ])

    if not class_folders:
        raise ValueError("No image classes found!")

    # Reset only our generated training output.
    for folder in [TRAIN_DIR, VAL_DIR]:
        if folder.exists():
            shutil.rmtree(folder)

        folder.mkdir(parents=True, exist_ok=True)

    results = []
    total_train = 0
    total_val = 0

    for class_folder in class_folders:

        class_name = class_folder.name
        images = get_images(class_folder)

        # Shuffle consistently
        random.shuffle(images)

        # Keep at least one image in each split
        if len(images) < 2:
            print(f"Skipping {class_name}: insufficient images")
            continue

        split_index = int(len(images) * TRAIN_RATIO)
        split_index = max(1, min(split_index, len(images) - 1))

        train_images = images[:split_index]
        val_images = images[split_index:]

        train_class_dir = TRAIN_DIR / class_name
        val_class_dir = VAL_DIR / class_name

        train_class_dir.mkdir(parents=True)
        val_class_dir.mkdir(parents=True)

        # Copy training images
        for image_path in train_images:
            shutil.copy2(
                image_path,
                train_class_dir / image_path.name
            )

        # Copy validation images
        for image_path in val_images:
            shutil.copy2(
                image_path,
                val_class_dir / image_path.name
            )

        train_count = len(train_images)
        val_count = len(val_images)

        total_train += train_count
        total_val += val_count

        results.append({
            "class_name": class_name,
            "training_images": train_count,
            "validation_images": val_count,
            "total_images": len(images)
        })

        print(
            f"{class_name}: "
            f"Train={train_count}, Validation={val_count}"
        )

    # Save class statistics
    report_path = OUTPUT_DIR / "class_counts.csv"

    with open(report_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "class_name",
                "training_images",
                "validation_images",
                "total_images"
            ]
        )

        writer.writeheader()
        writer.writerows(results)

    print("\n" + "=" * 55)
    print("DATASET PREPARATION COMPLETED!")
    print("Number of classes:", len(results))
    print("Training images:", total_train)
    print("Validation images:", total_val)
    print("Total images:", total_train + total_val)
    print("Report saved:", report_path)
    print("=" * 55)


if __name__ == "__main__":
    prepare_dataset()
