
from PIL import Image
from services.predict import predict_waste

image_path = input("Enter the waste image path: ")

image = Image.open(image_path).convert("RGB")

result = predict_waste(image)

print("\n===== ECOSORTAI PREDICTION =====")

print("Predicted category:", result["category"])
print("Confidence:", result["confidence"], "%")

print("\nTop 3 predictions:")

for item in result["top_predictions"]:
    print(
        item["category"],
        "-",
        item["confidence"],
        "%"
    )
