
DISPOSAL_GUIDE = {
    "plastic": {
        "bin": "Dry Waste / Plastic Bin",
        "advice": "Clean and dry the plastic before recycling. Avoid mixing it with food waste."
    },
    "paper": {
        "bin": "Paper Recycling Bin",
        "advice": "Keep paper dry and separate from wet or oily waste."
    },
    "cardboard": {
        "bin": "Cardboard Recycling Bin",
        "advice": "Flatten cardboard boxes and remove tape where possible."
    },
    "metal": {
        "bin": "Metal Recycling Bin",
        "advice": "Clean metal containers before sending them for recycling."
    },
    "glass": {
        "bin": "Glass Recycling Bin",
        "advice": "Handle carefully. Keep broken glass separately in a safe, labelled container."
    },
    "cigarette": {
        "bin": "Residual Waste Bin",
        "advice": "Make sure cigarette waste is completely extinguished before disposal."
    },
    "styrofoam": {
        "bin": "Special Collection / Recycling Centre",
        "advice": "Keep clean and dry. Check whether your local recycling centre accepts it."
    },
    "other_waste": {
        "bin": "General Waste Bin",
        "advice": "Separate recyclable materials before disposing of the remaining waste."
    }
}


def get_disposal_recommendation(category):
    category = category.lower().strip()

    return DISPOSAL_GUIDE.get(
        category,
        {
            "bin": "General Waste Bin",
            "advice": "Check local waste segregation guidelines."
        }
    )
