import os
import cv2
from ultralytics import YOLO

# ----------------------------------------------------
# ✔ Correct model weights path (based on your screenshot)
# ----------------------------------------------------
WEIGHTS_PATH = r"D:\miniproject\best.pt"

# ----------------------------------------------------
# ✔ Set your test image path here
# ----------------------------------------------------
TEST_IMAGE = r"D:\miniproject\train_batch0.jpg"

# ----------------------------------------------------
# ✔ Check if paths exist
# ----------------------------------------------------
if not os.path.exists(WEIGHTS_PATH):
    print("❌ ERROR: Model weights not found at:", WEIGHTS_PATH)
    exit()

if not os.path.exists(TEST_IMAGE):
    print("❌ ERROR: Test image not found at:", TEST_IMAGE)
    exit()

# ----------------------------------------------------
# ✔ Load model and run inference
# ----------------------------------------------------
try:
    model = YOLO(WEIGHTS_PATH)
    print("✅ Model loaded successfully!")

    results = model.predict(source=TEST_IMAGE, conf=0.25)

    im_array = results[0].plot()
    cv2.imshow("YOLOv8 Detection Output", im_array)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

    print("\n--- Detection Results ---")
    for box in results[0].boxes:
        cls = int(box.cls[0])
        label = model.names[cls]
        conf = float(box.conf[0])
        print(f"{label} ({conf:.2f})")

except Exception as e:
    print("\n❌ Runtime Error:", str(e))
