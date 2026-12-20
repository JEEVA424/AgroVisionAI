"""Plant / Leaf vs Non-Plant screening validator for AgroVision AI.

Supports both:
- **3-class model (primary):** ``models/plant_screening_model.keras``
  classes: ``["leaf_only", "whole_plant", "non_plant"]``
- **Binary backup model (fallback):** ``models/leaf_screening_model.keras``
  classes: ``["leaf", "non_leaf"]``

When neither explicit ``model_path`` nor ``model`` is supplied, the validator
prefers the 3-class model if present on disk and falls back to the binary
backup model automatically so existing deployments keep working.
"""

import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

import numpy as np
from PIL import Image, UnidentifiedImageError

from config import (
    IMAGE_SIZE,
    LEAF_ACCEPT_THRESHOLD,
    LEAF_SCREENING_CLASS_NAMES_PATH,
    LEAF_SCREENING_MODEL_PATH,
    NON_LEAF_REJECT_THRESHOLD,
    PLANT_SCREENING_CLASS_NAMES_PATH,
    PLANT_SCREENING_MODEL_PATH,
    WHOLE_PLANT_ACCEPT_THRESHOLD,
)

BINARY_CLASS_NAMES = ["leaf", "non_leaf"]
MULTICLASS_CLASS_NAMES = ["leaf_only", "whole_plant", "non_plant"]


class LeafScreeningValidator:
    """Lazy-loading wrapper for 3-class plant screening with binary fallback."""

    def __init__(
        self,
        model_path: Optional[Union[str, Path]] = None,
        class_names_path: Optional[Union[str, Path]] = None,
        leaf_threshold: float = LEAF_ACCEPT_THRESHOLD,
        whole_plant_threshold: float = WHOLE_PLANT_ACCEPT_THRESHOLD,
        non_leaf_threshold: float = NON_LEAF_REJECT_THRESHOLD,
        model=None,
        class_names: Optional[List[str]] = None,
    ) -> None:
        self.leaf_threshold = float(leaf_threshold)
        self.whole_plant_threshold = float(whole_plant_threshold)
        self.non_leaf_threshold = float(non_leaf_threshold)
        self._model = model
        self._load_error: Optional[str] = None
        self.model_mode: str = "unknown"

        if model_path is not None:
            self.model_path = Path(model_path)
            self.class_names_path = (
                Path(class_names_path)
                if class_names_path is not None
                else LEAF_SCREENING_CLASS_NAMES_PATH
            )
        elif PLANT_SCREENING_MODEL_PATH.exists():
            self.model_path = PLANT_SCREENING_MODEL_PATH
            self.class_names_path = PLANT_SCREENING_CLASS_NAMES_PATH
        else:
            self.model_path = LEAF_SCREENING_MODEL_PATH
            self.class_names_path = LEAF_SCREENING_CLASS_NAMES_PATH

        if class_names is not None:
            self.class_names = [str(c) for c in class_names]
            self.model_mode = "3class" if len(self.class_names) == 3 else "binary"
        else:
            self.class_names = list(BINARY_CLASS_NAMES)
            self.model_mode = "binary"

        if self._model is None:
            self._load_model()

    def _load_model(self) -> None:
        if not self.model_path.exists():
            self._load_error = f"Screening model not found: {self.model_path}"
            return

        if self.class_names_path.exists():
            try:
                with open(self.class_names_path, "r", encoding="utf-8") as fh:
                    loaded_names = json.load(fh)
                if isinstance(loaded_names, list) and len(loaded_names) in (2, 3):
                    self.class_names = [str(n) for n in loaded_names]
                    self.model_mode = "3class" if len(self.class_names) == 3 else "binary"
            except (OSError, ValueError):
                pass

        try:
            import tensorflow as tf

            self._model = tf.keras.models.load_model(self.model_path, compile=False)
            output_dim = int(self._model.output_shape[-1])
            if output_dim == 3:
                self.model_mode = "3class"
                if len(self.class_names) != 3:
                    self.class_names = list(MULTICLASS_CLASS_NAMES)
            else:
                self.model_mode = "binary"
                if len(self.class_names) != 2:
                    self.class_names = list(BINARY_CLASS_NAMES)
            self._load_error = None
        except Exception as exc:
            self._model = None
            self._load_error = f"Failed to load screening model: {exc}"

    @property
    def is_available(self) -> bool:
        """Return True when the screening model is loaded and ready for inference."""
        return self._model is not None

    @property
    def load_error(self) -> Optional[str]:
        return self._load_error

    def _preprocess(self, image_source) -> np.ndarray:
        """Convert image path, file-like object, or PIL image to model input tensor.

        Uses bilinear resizing + MobileNetV2 ``preprocess_input`` scaling
        (``[-1, 1]``) to match training exactly.
        """
        if isinstance(image_source, Image.Image):
            image = image_source.convert("RGB")
        else:
            with Image.open(image_source) as img:
                image = img.convert("RGB")

        image = image.resize(IMAGE_SIZE, resample=Image.Resampling.BILINEAR)
        arr = np.asarray(image, dtype=np.float32)
        arr = (arr / 127.5) - 1.0
        return np.expand_dims(arr, axis=0)

    def _extract_3class_probabilities(self, arr: np.ndarray) -> Dict[str, float]:
        if arr.size != 3:
            raise ValueError(f"Expected 3-class output, got shape {arr.shape}")
        if not np.isfinite(arr).all():
            raise ValueError("Screening model returned non-finite probabilities.")
        probs = {name: float(np.clip(arr[i], 0.0, 1.0)) for i, name in enumerate(self.class_names)}
        return {
            "leaf_only": probs.get("leaf_only", 0.0),
            "whole_plant": probs.get("whole_plant", 0.0),
            "non_plant": probs.get("non_plant", 0.0),
        }

    def _extract_probabilities(self, raw_output: np.ndarray) -> Tuple[float, float]:
        """Binary compatibility helper returning ``(leaf_probability, non_leaf_probability)``."""
        arr = np.asarray(raw_output, dtype=np.float64).reshape(-1)
        if arr.size == 1:
            p_pos = float(np.clip(arr[0], 0.0, 1.0))
            if self.class_names == ["leaf", "non_leaf"]:
                p_non_leaf = p_pos
                p_leaf = 1.0 - p_non_leaf
            else:
                p_leaf = p_pos
                p_non_leaf = 1.0 - p_leaf
        elif arr.size == 2:
            if "leaf" in self.class_names and "non_leaf" in self.class_names:
                p_leaf = float(np.clip(arr[self.class_names.index("leaf")], 0.0, 1.0))
                p_non_leaf = float(np.clip(arr[self.class_names.index("non_leaf")], 0.0, 1.0))
            else:
                p_leaf = float(np.clip(arr[0], 0.0, 1.0))
                p_non_leaf = float(np.clip(arr[1], 0.0, 1.0))
        else:
            raise ValueError(f"Unexpected screening model output shape: {arr.shape}")

        if not (np.isfinite(p_leaf) and np.isfinite(p_non_leaf)):
            raise ValueError("Screening model returned non-finite probabilities.")
        return p_leaf, p_non_leaf

    def classify_probabilities(self, leaf_probability: float, non_leaf_probability: float) -> str:
        """Apply binary thresholds returning 'leaf', 'non_leaf', or 'uncertain'."""
        if leaf_probability >= self.leaf_threshold and leaf_probability > non_leaf_probability:
            return "leaf"
        if non_leaf_probability >= self.non_leaf_threshold and non_leaf_probability > leaf_probability:
            return "non_leaf"
        return "uncertain"

    def classify_3class_probabilities(self, probs: Dict[str, float]) -> str:
        """Apply 3-class thresholds returning 'leaf_only', 'whole_plant', 'non_plant', or 'uncertain'."""
        p_leaf = float(probs.get("leaf_only", 0.0))
        p_whole = float(probs.get("whole_plant", 0.0))
        p_non = float(probs.get("non_plant", 0.0))

        if p_non >= self.non_leaf_threshold and p_non > p_leaf and p_non > p_whole:
            return "non_plant"
        if p_leaf >= self.leaf_threshold and p_leaf > p_non and p_leaf >= p_whole:
            return "leaf_only"
        if p_whole >= self.whole_plant_threshold and p_whole > p_non and p_whole > p_leaf:
            return "whole_plant"
        return "uncertain"

    def predict(self, image_source) -> Dict:
        """Run plant/leaf screening on an uploaded image.

        Returns a dict containing:
        - ``status``: ``'leaf'`` | ``'leaf_only'`` | ``'whole_plant'`` |
                      ``'non_leaf'`` | ``'non_plant'`` | ``'uncertain'`` | ``'error'``
        - ``model_mode``: ``'3class'`` | ``'binary'``
        - ``leaf_probability``: float (for 3-class: ``p_leaf_only + p_whole_plant``)
        - ``non_leaf_probability``: float (for 3-class: ``p_non_plant``)
        - ``probabilities``: optional dict with per-class probabilities
        - ``error``: str or None
        """
        if not self.is_available:
            return {
                "status": "error",
                "model_mode": self.model_mode,
                "leaf_probability": None,
                "non_leaf_probability": None,
                "probabilities": None,
                "error": self._load_error or "Screening model is unavailable.",
            }

        try:
            tensor = self._preprocess(image_source)
            raw_pred = np.asarray(self._model.predict(tensor, verbose=0), dtype=np.float64).reshape(-1)

            if raw_pred.size == 3:
                probs = self._extract_3class_probabilities(raw_pred)
                status = self.classify_3class_probabilities(probs)
                return {
                    "status": status,
                    "model_mode": "3class",
                    "leaf_probability": float(min(1.0, probs["leaf_only"] + probs["whole_plant"])),
                    "non_leaf_probability": probs["non_plant"],
                    "probabilities": probs,
                    "error": None,
                }

            p_leaf, p_non_leaf = self._extract_probabilities(raw_pred)
            status = self.classify_probabilities(p_leaf, p_non_leaf)
            return {
                "status": status,
                "model_mode": "binary",
                "leaf_probability": p_leaf,
                "non_leaf_probability": p_non_leaf,
                "probabilities": {"leaf": p_leaf, "non_leaf": p_non_leaf},
                "error": None,
            }
        except (UnidentifiedImageError, OSError, ValueError) as exc:
            return {
                "status": "error",
                "model_mode": self.model_mode,
                "leaf_probability": None,
                "non_leaf_probability": None,
                "probabilities": None,
                "error": f"Image could not be screened: {exc}",
            }
        except Exception as exc:
            return {
                "status": "error",
                "model_mode": self.model_mode,
                "leaf_probability": None,
                "non_leaf_probability": None,
                "probabilities": None,
                "error": f"Screening failed: {exc}",
            }
