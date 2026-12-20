
from pathlib import Path
import numpy as np
import tensorflow as tf

from sklearn.model_selection import train_test_split

# ---------------------------------------
# 1. Configuration
# ---------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_DIR = BASE_DIR / "dataset" / "prepared_17class"

IMAGE_SIZE = (160, 160)
BATCH_SIZE = 8
RANDOM_STATE = 42

AUTOTUNE = tf.data.AUTOTUNE

# ---------------------------------------
# 2. Read category folders
# ---------------------------------------

CATEGORIES = sorted([
    folder.name
    for folder in DATASET_DIR.iterdir()
    if folder.is_dir()
])

print("\nDetected categories:", CATEGORIES)

if len(CATEGORIES) != 17:
    raise ValueError(
        f"Expected 17 categories, found {len(CATEGORIES)}"
    )

# ---------------------------------------
# 3. Collect image paths
# ---------------------------------------

def collect_image_paths():

    paths = []
    labels = []

    valid_extensions = {
        ".jpg", ".jpeg", ".png",
        ".bmp", ".webp"
    }

    for label, category in enumerate(CATEGORIES):

        class_dir = DATASET_DIR / category

        class_files = sorted([
            p for p in class_dir.iterdir()
            if p.is_file()
            and p.suffix.lower() in valid_extensions
        ])

        if len(class_files) < 3:
            raise ValueError(
                f"Not enough images in {category}"
            )

        paths.extend([str(p) for p in class_files])
        labels.extend([label] * len(class_files))

        print(f"{category}: {len(class_files)} images")

    return (
        np.array(paths),
        np.array(labels, dtype=np.int32)
    )

# ---------------------------------------
# 4. Load and preprocess images
# ---------------------------------------

def load_image(path, label):

    image_bytes = tf.io.read_file(path)

    image = tf.io.decode_image(
        image_bytes,
        channels=3,
        expand_animations=False
    )

    image.set_shape([None, None, 3])

    image = tf.image.resize(
        image,
        IMAGE_SIZE
    )

    image = tf.cast(image, tf.float32) / 255.0

    return image, label

# ---------------------------------------
# 5. Create TensorFlow datasets
# ---------------------------------------

def make_dataset(paths, labels, training=False):

    dataset = tf.data.Dataset.from_tensor_slices(
        (paths, labels)
    )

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

# ---------------------------------------
# 6. Split dataset
# ---------------------------------------

all_paths, all_labels = collect_image_paths()

train_paths, temp_paths, train_labels, temp_labels = (
    train_test_split(
        all_paths,
        all_labels,
        test_size=0.30,
        random_state=RANDOM_STATE,
        stratify=all_labels
    )
)

val_paths, test_paths, val_labels, test_labels = (
    train_test_split(
        temp_paths,
        temp_labels,
        test_size=0.50,
        random_state=RANDOM_STATE,
        stratify=temp_labels
    )
)

# ---------------------------------------
# 7. Build datasets
# ---------------------------------------

train_dataset = make_dataset(
    train_paths,
    train_labels,
    training=True
)

val_dataset = make_dataset(
    val_paths,
    val_labels
)

test_dataset = make_dataset(
    test_paths,
    test_labels
)

# ---------------------------------------
# 8. Display dataset information
# ---------------------------------------

print("\n===== 17-CLASS DATASET SUMMARY =====")

print("Total images:", len(all_paths))
print("Training images:", len(train_paths))
print("Validation images:", len(val_paths))
print("Testing images:", len(test_paths))

print("\n===== CLASS LABEL MAPPING =====")

for index, category in enumerate(CATEGORIES):
    print(index, ":", category)

print("\n17-class dataset preparation completed!")
