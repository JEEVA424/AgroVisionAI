
import json
from pathlib import Path

import numpy as np
import tensorflow as tf
from PIL import Image

# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = BASE_DIR / "models" / "agrovision_best.keras"
CLASS_NAMES_PATH = BASE_DIR / "models" / "class_names.json"

IMAGE_SIZE = (224, 224)



class AgroVisionPredictor:

    def __init__(self):
        if not MODEL_PATH.exists():
            raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

        if not CLASS_NAMES_PATH.exists():
            raise FileNotFoundError(
                f"Class names not found: {CLASS_NAMES_PATH}"
            )

        self.model = tf.keras.models.load_model(
            MODEL_PATH,
            compile=False
        )

        with open(CLASS_NAMES_PATH, "r", encoding="utf-8") as file:
            self.class_names = json.load(file)

    def predict(self, uploaded_image):

        image = Image.open(uploaded_image).convert("RGB")
        image = image.resize(IMAGE_SIZE, resample=Image.Resampling.BILINEAR)

        image_array = np.array(image, dtype=np.float32)

        # MobileNetV2 preprocessing
        image_array = tf.keras.applications.mobilenet_v2.preprocess_input(
            image_array
        )

        image_array = np.expand_dims(image_array, axis=0)

        predictions = self.model.predict(image_array, verbose=0)[0]

        predicted_index = int(np.argmax(predictions))

        return {
            "class_name": self.class_names[predicted_index],
            "confidence": float(predictions[predicted_index]),
            "all_predictions": predictions.tolist()
        }
