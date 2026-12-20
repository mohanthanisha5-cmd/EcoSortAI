import os
import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf

from sklearn.utils.class_weight import compute_class_weight

from prepare_dataset import (
    train_dataset,
    val_dataset,
    test_dataset,
    CATEGORIES,
    train_labels
)

# ---------------------------------------
# 1. Configuration
# ---------------------------------------

EPOCHS_INITIAL = 12
EPOCHS_FINE = 8

MODEL_DIR = "models"
os.makedirs(MODEL_DIR, exist_ok=True)

MODEL_PATH = os.path.join(
    MODEL_DIR, "ecosort_mobilenet.keras"
)

print("\nClasses:", CATEGORIES)

# ---------------------------------------
# 2. Calculate class weights
# ---------------------------------------

class_weights = compute_class_weight(
    class_weight="balanced",
    classes=np.arange(len(CATEGORIES)),
    y=np.array(train_labels)
)

class_weights = {
    i: float(weight)
    for i, weight in enumerate(class_weights)
}

print("\nClass weights:")
for i, category in enumerate(CATEGORIES):
    print(category, ":", round(class_weights[i], 3))

# ---------------------------------------
# 3. Data augmentation
# ---------------------------------------

augmentation = tf.keras.Sequential([
    tf.keras.layers.RandomFlip("horizontal"),
    tf.keras.layers.RandomRotation(0.08),
    tf.keras.layers.RandomZoom(0.1),
    tf.keras.layers.RandomContrast(0.1)
])

# ---------------------------------------
# 4. Load MobileNetV2
# ---------------------------------------

base_model = tf.keras.applications.MobileNetV2(
    input_shape=(224, 224, 3),
    include_top=False,
    weights="imagenet"
)

base_model.trainable = False

# MobileNetV2 expects preprocessing to [-1, 1]
inputs = tf.keras.Input(shape=(224, 224, 3))

x = augmentation(inputs)

x = tf.keras.layers.Rescaling(
    scale=2.0,
    offset=-1.0
)(x)

x = base_model(x, training=False)

x = tf.keras.layers.GlobalAveragePooling2D()(x)

x = tf.keras.layers.Dropout(0.3)(x)

outputs = tf.keras.layers.Dense(
    len(CATEGORIES),
    activation="softmax"
)(x)

model = tf.keras.Model(inputs, outputs)

# ---------------------------------------
# 5. Compile model
# ---------------------------------------

model.compile(
    optimizer=tf.keras.optimizers.Adam(
        learning_rate=0.0005
    ),
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

model.summary()

callbacks = [
    tf.keras.callbacks.EarlyStopping(
        monitor="val_loss",
        patience=4,
        restore_best_weights=True
    ),

    tf.keras.callbacks.ModelCheckpoint(
        MODEL_PATH,
        monitor="val_loss",
        save_best_only=True
    )
]

# ---------------------------------------
# 6. Initial training
# ---------------------------------------

print("\n===== STAGE 1: FEATURE EXTRACTION =====")

history1 = model.fit(
    train_dataset,
    validation_data=val_dataset,
    epochs=EPOCHS_INITIAL,
    class_weight=class_weights,
    callbacks=callbacks
)

# ---------------------------------------
# 7. Fine-tuning
# ---------------------------------------

print("\n===== STAGE 2: FINE-TUNING =====")

base_model.trainable = True

# Freeze most layers and fine-tune
# only the final 30 layers.
for layer in base_model.layers[:-30]:
    layer.trainable = False

# Keep BatchNormalization layers frozen.
for layer in base_model.layers:
    if isinstance(
        layer,
        tf.keras.layers.BatchNormalization
    ):
        layer.trainable = False

model.compile(
    optimizer=tf.keras.optimizers.Adam(
        learning_rate=0.00001
    ),
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

history2 = model.fit(
    train_dataset,
    validation_data=val_dataset,
    epochs=EPOCHS_FINE,
    class_weight=class_weights,
    callbacks=callbacks
)

# ---------------------------------------
# 8. Evaluate model
# ---------------------------------------

print("\n===== TEST EVALUATION =====")

best_model = tf.keras.models.load_model(MODEL_PATH)

test_loss, test_accuracy = best_model.evaluate(
    test_dataset
)

print("\nMobileNetV2 Test Loss:", round(test_loss, 4))
print(
    "MobileNetV2 Test Accuracy:",
    round(test_accuracy * 100, 2),
    "%"
)

# ---------------------------------------
# 9. Combine training history
# ---------------------------------------

accuracy = (
    history1.history["accuracy"]
    + history2.history["accuracy"]
)

val_accuracy = (
    history1.history["val_accuracy"]
    + history2.history["val_accuracy"]
)

loss = (
    history1.history["loss"]
    + history2.history["loss"]
)

val_loss = (
    history1.history["val_loss"]
    + history2.history["val_loss"]
)

# ---------------------------------------
# 10. Save accuracy graph
# ---------------------------------------

plt.figure(figsize=(8, 5))

plt.plot(accuracy, label="Training Accuracy")
plt.plot(val_accuracy, label="Validation Accuracy")

plt.title("EcoSortAI MobileNetV2 Accuracy")
plt.xlabel("Epoch")
plt.ylabel("Accuracy")
plt.legend()
plt.grid(True)

plt.savefig(
    os.path.join(MODEL_DIR, "mobilenet_accuracy.png")
)

plt.close()

# ---------------------------------------
# 11. Save loss graph
# ---------------------------------------

plt.figure(figsize=(8, 5))

plt.plot(loss, label="Training Loss")
plt.plot(val_loss, label="Validation Loss")

plt.title("EcoSortAI MobileNetV2 Loss")
plt.xlabel("Epoch")
plt.ylabel("Loss")
plt.legend()
plt.grid(True)

plt.savefig(
    os.path.join(MODEL_DIR, "mobilenet_loss.png")
)

plt.close()

print("\nMobileNetV2 training completed!")
print("Model:", MODEL_PATH)
print("Accuracy graph saved.")
print("Loss graph saved.")