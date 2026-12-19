
from pathlib import Path
DATASET_DIR = Path("data/raw/PlantVillage/PlantVillage")

print("\nAGROVISION AI - DATASET INSPECTION")
print("=" * 50)

if not DATASET_DIR.exists():
    print("Dataset folder not found!")
    print("Expected location:", DATASET_DIR.resolve())
    raise SystemExit(1)

image_extensions = {".jpg", ".jpeg", ".png", ".bmp"}

total_images = 0

for folder in sorted(DATASET_DIR.iterdir()):

    if not folder.is_dir():
        continue

    images = [
        file for file in folder.iterdir()
        if file.is_file()
        and file.suffix.lower() in image_extensions
    ]

    count = len(images)

    if count > 0:
        print(f"{folder.name}: {count} images")
        total_images += count

print("=" * 50)
print("TOTAL IMAGES:", total_images)

if total_images == 0:
    print("No images found. Check your extracted folder structure.")
else:
    print("Dataset inspection completed!")
