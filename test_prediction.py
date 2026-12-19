
from src.utils.predictor import AgroVisionPredictor

print("Loading AgroVision AI model...")

predictor = AgroVisionPredictor()

print("Model loaded successfully!")

image_path = input("Enter the path of a leaf image: ").strip().strip('"')

print("\nAnalyzing leaf image...")

result = predictor.predict(image_path)

print("\n===== AGROVISION AI RESULT =====")
print("Predicted class:", result["class_name"])
print("Confidence:", f"{result['confidence'] * 100:.2f}%")
print("================================")
