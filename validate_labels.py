
from pathlib import Path

root = Path("dataset/yolo_waste")

for split in ["train", "valid", "test"]:
    folder = root / split / "labels"
    files = list(folder.glob("*.txt"))

    invalid = 0
    boxes = 0

    for file in files:
        for line in file.read_text(encoding="utf-8").splitlines():
            try:
                values = [float(v) for v in line.split()]

                if len(values) != 5:
                    raise ValueError()

                cls, x, y, w, h = values

                if not cls.is_integer() or not 0 <= cls < 9:
                    raise ValueError()

                if not all(0 <= v <= 1 for v in [x, y, w, h]):
                    raise ValueError()

                if w <= 0 or h <= 0:
                    raise ValueError()

                boxes += 1

            except Exception:
                invalid += 1

    print(f"\n{split.upper()}")
    print("Label files:", len(files))
    print("Bounding boxes:", boxes)
    print("Invalid labels:", invalid)
