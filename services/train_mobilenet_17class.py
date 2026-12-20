
import os
import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf

from sklearn.utils.class_weight import compute_class_weight

from prepare_dataset_17class import (
    train_dataset,
    val_dataset,
    test_dataset,
    CATEGORIES,
    train_labels
)

# ---------------------------------------
# 1. Configuration
# ---------------------------------------

EPOCHS_INITIAL = 5
EPOCHS_FINE = 3

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

MODEL_DIR = os.path.join(BASE_DIR, "models")
os.makedirs(MODEL_DIR, exist_ok=True)

MODEL_PATH = os.path.join(
    MODEL_DIR,
    "ecosort_mobilenet_17class.keras"
)

print("\nTraining categories:", CATEGORIES)

# ---------------------------------------
# 2. Class weights
# ---------------------------------------

class_weights_array = compute_class_weight(
    class_weight="balanced",
    classes=np.arange(len(CATEGORIES)),
    y=np.array(train_labels)
)

class_weights = {
    i: float(weight)
    for i, weight in enumerate(class_weights_array)
}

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
# 4. MobileNetV2 base model
# ---------------------------------------

base_model = tf.keras.applications.MobileNetV2(
    input_shape=(160, 160, 3),
    include_top=False,
    weights="imagenet"
)

base_model.trainable = False

inputs = tf.keras.Input(shape=(160, 160, 3))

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
# 5. Compile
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

for layer in base_model.layers[:-30]:
    layer.trainable = False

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
# 8. Test evaluation
# ---------------------------------------

print("\n===== TEST EVALUATION =====")

best_model = tf.keras.models.load_model(MODEL_PATH)

test_loss, test_accuracy = best_model.evaluate(
    test_dataset
)

print("Test Loss:", round(test_loss, 4))
print("Test Accuracy:", round(test_accuracy * 100, 2), "%")

# ---------------------------------------
# 9. Combine history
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
# 10. Save graphs
# ---------------------------------------

plt.figure(figsize=(8, 5))
plt.plot(accuracy, label="Training Accuracy")
plt.plot(val_accuracy, label="Validation Accuracy")
plt.title("EcoSortAI 17-Class Accuracy")
plt.xlabel("Epoch")
plt.ylabel("Accuracy")
plt.legend()
plt.grid(True)

plt.savefig(
    os.path.join(MODEL_DIR, "mobilenet_17class_accuracy.png")
)
plt.close()

plt.figure(figsize=(8, 5))
plt.plot(loss, label="Training Loss")
plt.plot(val_loss, label="Validation Loss")
plt.title("EcoSortAI 17-Class Loss")
plt.xlabel("Epoch")
plt.ylabel("Loss")
plt.legend()
plt.grid(True)

plt.savefig(
    os.path.join(MODEL_DIR, "mobilenet_17class_loss.png")
)
plt.close()

print("\n17-class MobileNetV2 training completed!")
print("Model saved:", MODEL_PATH)
