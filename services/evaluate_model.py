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

# Load trained model
model = tf.keras.models.load_model(
    "models/ecosort_cnn.keras"
)

print("Model loaded successfully!")

# Get actual labels
y_true = np.concatenate([
    labels.numpy()
    for images, labels in test_dataset
])

# Predict test images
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

print("\n===== CLASSIFICATION REPORT =====")
print(report)

# Save report
os.makedirs("models", exist_ok=True)

with open("models/classification_report.txt", "w") as file:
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
    cmap="Blues",
    xticks_rotation=45,
    values_format="d"
)

plt.title("EcoSortAI - Confusion Matrix")
plt.tight_layout()

plt.savefig("models/confusion_matrix.png")
plt.close()

print("\nEvaluation completed!")
print("Classification report saved.")
print("Confusion matrix saved.")