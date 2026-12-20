
from pathlib import Path
from functools import lru_cache
import json

import numpy as np
import tensorflow as tf
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_6_PATH = BASE_DIR / "models" / "ecosort_mobilenet.keras"
MODEL_17_PATH = BASE_DIR / "models" / "ecosort_mobilenet_17class.keras"
CLASS_NAMES_PATH = BASE_DIR / "models" / "class_names_17class.json"

CATEGORIES_6 = [
    "cardboard", "glass", "metal", "paper", "plastic", "trash"
]

# Separate recommendations for the 17 classes.
GUIDES_17 = {
    "Battery": (
        "Take batteries to an authorised battery collection point.",
        "Batteries require specialised recycling to recover materials safely.",
        "Use rechargeable batteries where suitable.",
        "Never put batteries in household waste or burn them."
    ),
    "Keyboard": (
        "Send the keyboard to an authorised e-waste collection centre.",
        "Electronic components and plastics may be recovered through e-waste recycling.",
        "Donate a working keyboard or reuse its parts.",
        "Do not put electronic devices in ordinary recycling bins."
    ),
    "Microwave": (
        "Arrange collection through an authorised e-waste or appliance recycler.",
        "Specialist facilities can recover metals and other components.",
        "Repair or donate a working appliance.",
        "Do not dismantle the appliance yourself."
    ),
    "Mobile": (
        "Take the phone to an authorised e-waste or take-back centre.",
        "Specialist recycling can recover valuable electronic materials.",
        "Repair, trade in, or donate a working phone.",
        "Erase personal data before handing over the device."
    ),
    "Mouse": (
        "Take the mouse to an authorised e-waste collection point.",
        "Electronic components and plastics may be recovered.",
        "Reuse or donate a working mouse.",
        "Do not put electronic accessories in household waste."
    ),
    "PCB": (
        "Send printed circuit boards to an authorised e-waste recycler.",
        "Specialist facilities recover metals and electronic materials.",
        "Reuse suitable boards only through qualified repair or reuse services.",
        "Do not burn or dismantle circuit boards."
    ),
    "Player": (
        "Take the media player to an authorised e-waste collection centre.",
        "Specialist recyclers can recover electronic components.",
        "Repair, reuse, or donate a working device.",
        "Remove personal data or storage media where applicable."
    ),
    "Printer": (
        "Use an authorised e-waste or printer take-back collection service.",
        "Printers contain recyclable metals, plastics, and electronic parts.",
        "Reuse or donate a working printer.",
        "Handle ink and toner cartridges according to their collection instructions."
    ),
    "Television": (
        "Arrange collection through an authorised e-waste recycler.",
        "Specialist facilities can recover materials from electronic displays.",
        "Repair or donate a working television.",
        "Do not break or dismantle the screen."
    ),
    "Washing Machine": (
        "Arrange collection through an authorised appliance or e-waste recycler.",
        "Metal and other components can be recovered by specialist facilities.",
        "Repair, resell, or donate a working machine.",
        "Use an authorised collection service for bulky appliances."
    ),
    "cardboard": (
        "Place clean, dry cardboard in the paper/cardboard recycling stream.",
        "Cardboard can be pulped and made into new paper products.",
        "Reuse boxes for storage or packaging.",
        "Flatten boxes and keep them dry."
    ),
    "glass": (
        "Use a designated glass collection container where available.",
        "Suitable glass containers can be processed into new glass products.",
        "Reuse intact jars and bottles.",
        "Never put broken glass loose in a bin."
    ),
    "metal": (
        "Place accepted clean metal items in the metal recycling stream.",
        "Suitable metals can be recovered and reused.",
        "Reuse clean metal containers where practical.",
        "Empty containers and handle sharp edges safely."
    ),
    "organic": (
        "Place suitable food and garden waste in an organic-waste collection bin.",
        "Organic waste can be composted or processed into biogas.",
        "Compost suitable food scraps at home.",
        "Keep plastic and other non-organic materials out of compost."
    ),
    "paper": (
        "Place clean, dry paper in the paper recycling stream.",
        "Suitable paper can be pulped into recycled paper products.",
        "Reuse one-sided sheets for notes and crafts.",
        "Keep oily, wet, or food-soiled paper out of paper recycling."
    ),
    "plastic": (
        "Separate plastic and use the collection stream that accepts its type.",
        "Some plastics can be cleaned and processed into new products.",
        "Reuse suitable clean containers when safe.",
        "Check local recycling rules; not every plastic type is accepted."
    ),
    "trash": (
        "Use residual waste collection only after checking for special disposal routes.",
        "Mixed or contaminated waste may not be suitable for conventional recycling.",
        "Reuse or recover clean, separable components where possible.",
        "Batteries, electronics, chemicals, and medicines need separate collection."
    )
}

E_WASTE = {
    "Battery", "Keyboard", "Microwave", "Mobile", "Mouse",
    "PCB", "Player", "Printer", "Television", "Washing Machine"
}

BIN_GUIDES_17 = {}

for category in CATEGORIES_6:
    BIN_GUIDES_17[category] = {
        "bin": {
            "cardboard": "Paper / cardboard recycling bin",
            "glass": "Glass collection bin",
            "metal": "Metal / dry recyclable bin",
            "paper": "Paper recycling bin",
            "plastic": "Accepted plastic / dry-waste recycling bin",
            "trash": "Residual waste bin, if no special route applies"
        }[category],
        "colour_note": "Follow the labels and rules of your local waste collection service.",
        "prepare": "Separate, empty, and clean the item where appropriate."
    }

for category in E_WASTE:
    BIN_GUIDES_17[category] = {
        "bin": "Authorised e-waste / battery / appliance collection centre",
        "colour_note": "Do not use an ordinary household recycling bin.",
        "prepare": "Keep the item separate and use an authorised collection service."
    }

BIN_GUIDES_17["organic"] = {
    "bin": "Wet waste / organic compost collection bin",
    "colour_note": "Follow your local wet-waste collection rules.",
    "prepare": "Remove plastic and other non-compostable materials."
}


@lru_cache(maxsize=1)
def load_6class_model():
    if not MODEL_6_PATH.exists():
        raise FileNotFoundError(f"6-class model not found: {MODEL_6_PATH}")
    return tf.keras.models.load_model(MODEL_6_PATH)


@lru_cache(maxsize=1)
def load_17class_model():
    if not MODEL_17_PATH.exists():
        raise FileNotFoundError(f"17-class model not found: {MODEL_17_PATH}")
    return tf.keras.models.load_model(MODEL_17_PATH)


@lru_cache(maxsize=1)
def load_17class_names():
    if not CLASS_NAMES_PATH.exists():
        raise FileNotFoundError(f"Class names file not found: {CLASS_NAMES_PATH}")

    with open(CLASS_NAMES_PATH, "r", encoding="utf-8") as file:
        categories = json.load(file)

    if len(categories) != 17:
        raise ValueError("Expected exactly 17 category names.")

    return categories


def predict_waste(image, model_type="6-class"):
    """Predict one waste image using the selected classifier."""

    if not isinstance(image, Image.Image):
        image = Image.open(image)

    image = image.convert("RGB")

    if model_type == "17-class":
        model = load_17class_model()
        categories = load_17class_names()
        image_size = (160, 160)
    else:
        model = load_6class_model()
        categories = CATEGORIES_6
        image_size = (224, 224)

    image = image.resize(image_size)

    image_array = np.asarray(image, dtype=np.float32) / 255.0
    image_array = np.expand_dims(image_array, axis=0)

    predictions = np.asarray(
        model.predict(image_array, verbose=0)[0]
    )

    if predictions.ndim != 1 or len(predictions) != len(categories):
        raise ValueError(
            f"Model output does not match {len(categories)} categories."
        )

    predicted_index = int(np.argmax(predictions))
    category = categories[predicted_index]

    top_indices = np.argsort(predictions)[::-1][:3]

    top_predictions = [
        {
            "category": categories[int(index)],
            "confidence": round(float(predictions[index]) * 100, 2)
        }
        for index in top_indices
    ]

    if model_type == "17-class":
        disposal, recycling, reuse, tip = GUIDES_17[category]
        recommendation = {
            "disposal": disposal,
            "recycling": recycling,
            "reuse": reuse,
            "tip": tip
        }
        bin_recommendation = BIN_GUIDES_17[category]
    else:
        recommendation = {
            "disposal": f"Follow the local disposal rules for {category}.",
            "recycling": f"Check whether {category} is accepted by your local recycling service.",
            "reuse": "Reuse the item where practical and safe.",
            "tip": "Separate clean recyclable materials from contaminated waste."
        }
        bin_recommendation = {
            "bin": f"Use the appropriate {category} collection stream.",
            "colour_note": "Bin colours and accepted materials vary by municipality.",
            "prepare": "Follow the instructions on your local collection bin."
        }

    return {
        "category": category,
        "confidence": round(float(predictions[predicted_index]) * 100, 2),
        "recommendation": recommendation,
        "bin_recommendation": bin_recommendation,
        "top_predictions": top_predictions,
        "model_type": model_type
    }
