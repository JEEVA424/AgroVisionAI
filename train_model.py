
import json
from pathlib import Path

import numpy as np
import tensorflow as tf

# -----------------------------
# 1. Configuration
# -----------------------------
IMAGE_SIZE = (224, 224)
BATCH_SIZE = 16
EPOCHS = 10
SEED = 42

TRAIN_DIR = Path("data/processed/train")
VAL_DIR = Path("data/processed/validation")
MODEL_DIR = Path("models")

MODEL_DIR.mkdir(parents=True, exist_ok=True)

# -----------------------------
# 2. Load datasets
# -----------------------------
print("Loading training dataset...")

train_ds = tf.keras.utils.image_dataset_from_directory(
    TRAIN_DIR,
    image_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="int",
    shuffle=True,
    seed=SEED
)

val_ds = tf.keras.utils.image_dataset_from_directory(
    VAL_DIR,
    image_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="int",
    shuffle=False
)

class_names = train_ds.class_names
num_classes = len(class_names)

print("Classes:", class_names)
print("Number of classes:", num_classes)

if val_ds.class_names != class_names:
    raise ValueError("Training and validation class names do not match.")

# Save class names for later predictions
with open(MODEL_DIR / "class_names.json", "w") as f:
    json.dump(class_names, f, indent=4)

# -----------------------------
# 3. Calculate class weights
# -----------------------------
class_counts = []

for class_name in class_names:
    folder = TRAIN_DIR / class_name
    count = sum(1 for p in folder.iterdir() if p.is_file())
    class_counts.append(count)

total_images = sum(class_counts)

class_weights = {
    i: total_images / (num_classes * count)
    for i, count in enumerate(class_counts)
}

print("Class weights calculated.")

# -----------------------------
# 4. Preprocess datasets
# -----------------------------
AUTOTUNE = tf.data.AUTOTUNE

def preprocess(image, label):
    image = tf.keras.applications.mobilenet_v2.preprocess_input(image)
    return image, label

train_ds = train_ds.map(
    preprocess,
    num_parallel_calls=AUTOTUNE
).prefetch(AUTOTUNE)

val_ds = val_ds.map(
    preprocess,
    num_parallel_calls=AUTOTUNE
).prefetch(AUTOTUNE)

# -----------------------------
# 5. Data augmentation
# -----------------------------
augmentation = tf.keras.Sequential([
    tf.keras.layers.RandomFlip("horizontal"),
    tf.keras.layers.RandomRotation(0.1),
    tf.keras.layers.RandomZoom(0.1)
], name="data_augmentation")

# -----------------------------
# 6. Build MobileNetV2 model
# -----------------------------
print("Building MobileNetV2 model...")

base_model = tf.keras.applications.MobileNetV2(
    input_shape=(224, 224, 3),
    include_top=False,
    weights="imagenet"
)

base_model.trainable = False

inputs = tf.keras.Input(shape=(224, 224, 3))

x = augmentation(inputs)
x = base_model(x, training=False)
x = tf.keras.layers.GlobalAveragePooling2D()(x)
x = tf.keras.layers.Dropout(0.3)(x)
outputs = tf.keras.layers.Dense(
    num_classes,
    activation="softmax"
)(x)

model = tf.keras.Model(inputs, outputs)

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

model.summary()

# -----------------------------
# 7. Training callbacks
# -----------------------------
callbacks = [
    tf.keras.callbacks.ModelCheckpoint(
        filepath=str(MODEL_DIR / "agrovision_best.keras"),
        monitor="val_accuracy",
        save_best_only=True,
        verbose=1
    ),
    tf.keras.callbacks.EarlyStopping(
        monitor="val_loss",
        patience=3,
        restore_best_weights=True,
        verbose=1
    )
]

# -----------------------------
# 8. Train model
# -----------------------------
print("\nStarting AgroVision AI training...")

history = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=EPOCHS,
    class_weight=class_weights,
    callbacks=callbacks
)

# -----------------------------
# 9. Save final model
# -----------------------------
model.save(MODEL_DIR / "agrovision_final.keras")

print("\nTraining completed!")
print("Best model: models/agrovision_best.keras")
print("Final model: models/agrovision_final.keras")
print("Class names: models/class_names.json")
