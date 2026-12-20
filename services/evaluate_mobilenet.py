import os
import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf

from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)

from prepare_dataset import test_dataset, CATEGORIES

# Load MobileNetV2 model
model = tf.keras.models.load_model(
    "models/ecosort_mobilenet.keras"
)

print("MobileNetV2 model loaded successfully!")

# Actual labels
y_true = np.concatenate([
    labels.numpy()
    for images, labels in test_dataset
])

# Predictions
predictions = model.predict(test_dataset)
y_pred = np.argmax(predictions, axis=1)

# Classification report
report = classification_report(
    y_true,
    y_pred,
    labels=list(range(len(CATEGORIES))),
    target_names=CATEGORIES,
    zero_division=0
)

print("\n===== MOBILENETV2 CLASSIFICATION REPORT =====")
print(report)

os.makedirs("models", exist_ok=True)

with open(
    "models/mobilenet_classification_report.txt",
    "w"
) as file:
    file.write(report)

# Confusion matrix
cm = confusion_matrix(
    y_true,
    y_pred,
    labels=list(range(len(CATEGORIES)))
)

display = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=CATEGORIES
)

fig, ax = plt.subplots(figsize=(9, 7))

display.plot(
    ax=ax,
    cmap="Greens",
    xticks_rotation=45,
    values_format="d"
)

plt.title("EcoSortAI - MobileNetV2 Confusion Matrix")
plt.tight_layout()

plt.savefig(
    "models/mobilenet_confusion_matrix.png"
)

plt.close()

print("\nEvaluation completed!")
print("Classification report saved.")
print("Confusion matrix saved.")