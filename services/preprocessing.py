import os
from PIL import Image

# Dataset directory
DATASET_DIR = "dataset/raw"

# Waste categories
CATEGORIES = [
    "cardboard",
    "glass",
    "metal",
    "paper",
    "plastic",
    "trash"
]

# Image size
IMAGE_SIZE = (224, 224)


def inspect_dataset():

    print("\n===== EcoSort AI Dataset Inspection =====\n")

    total_images = 0
    valid_images = 0
    invalid_images = 0

    for category in CATEGORIES:

        folder_path = os.path.join(DATASET_DIR, category)

        count = 0

        if not os.path.exists(folder_path):
            print(f"Folder not found: {folder_path}")
            continue

        for filename in os.listdir(folder_path):

            image_path = os.path.join(folder_path, filename)

            try:
                with Image.open(image_path) as img:
                    img.verify()

                count += 1
                valid_images += 1

            except Exception:
                print("Invalid image:", image_path)
                invalid_images += 1

        total_images += count

        print(f"{category}: {count} valid images")

    print("\n===== Dataset Summary =====")
    print("Total valid images:", valid_images)
    print("Invalid images:", invalid_images)
    print("Total files checked:", total_images + invalid_images)


if __name__ == "__main__":
    inspect_dataset()