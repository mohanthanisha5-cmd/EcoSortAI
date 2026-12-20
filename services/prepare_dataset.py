from pathlib import Path
import random
import numpy as np
import tensorflow as tf
from sklearn.model_selection import train_test_split
BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "dataset" / "raw"
CATEGORIES = ["cardboard", "glass", "metal", "paper", "plastic", "trash"]
IMAGE_SIZE = (224, 224)
BATCH_SIZE = 32
RANDOM_STATE = 42
AUTOTUNE = tf.data.AUTOTUNE

def collect_image_paths():
    paths, labels = [], []
    valid_extensions = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

    for label, category in enumerate(CATEGORIES):
        class_dir = DATASET_DIR / category

        if not class_dir.exists():
            raise FileNotFoundError(
                f"Missing class folder: {class_dir}"
            )

        class_files = [
            p for p in class_dir.iterdir()
            if p.is_file() and p.suffix.lower() in valid_extensions
        ]

        paths.extend([str(p) for p in class_files])
        labels.extend([label] * len(class_files))

    if not paths:
        raise ValueError(f"No images found in {DATASET_DIR}")

    return np.array(paths), np.array(labels, dtype=np.int32)
def load_image(path, label):
 image_bytes = tf.io.read_file(path)
 image = tf.io.decode_image(
 image_bytes, channels=3, expand_animations=False
 )
 image.set_shape([None, None, 3])
 image = tf.image.resize(image, IMAGE_SIZE)
 image = tf.cast(image, tf.float32) / 255.0
 return image, label

def make_dataset(paths, labels, training=False):
    dataset = tf.data.Dataset.from_tensor_slices((paths, labels))

    if training:
        dataset = dataset.shuffle(
            buffer_size=len(paths),
            seed=RANDOM_STATE,
            reshuffle_each_iteration=True
        )

    dataset = dataset.map(
        load_image,
        num_parallel_calls=AUTOTUNE
    )

    dataset = dataset.batch(BATCH_SIZE)
    dataset = dataset.prefetch(AUTOTUNE)

    return dataset
all_paths, all_labels = collect_image_paths()

train_paths, temp_paths, train_labels, temp_labels = train_test_split(
    all_paths,
    all_labels,
    test_size=0.30,
    random_state=RANDOM_STATE,
    stratify=all_labels
)

val_paths, test_paths, val_labels, test_labels = train_test_split(
    temp_paths,
    temp_labels,
    test_size=0.50,
    random_state=RANDOM_STATE,
    stratify=temp_labels
)

train_dataset = make_dataset(train_paths, train_labels, training=True)
val_dataset = make_dataset(val_paths, val_labels)
test_dataset = make_dataset(test_paths, test_labels)
print("Dataset preparation completed")
print("Classes:", CATEGORIES)
print("Total images:", len(all_paths))
print("Training images:", len(train_paths))
print("Validation images:", len(val_paths))
print("Testing images:", len(test_paths))
for images, labels in train_dataset.take(1):
 print("Image batch shape:", images.shape)
 print("Label batch shape:", labels.shape)
 print("Pixel range:", float(tf.reduce_min(images)),
 "to", float(tf.reduce_max(images)))