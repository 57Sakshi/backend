from flask import Flask, request, jsonify
from flask_cors import CORS
from ultralytics import YOLO

app = Flask(__name__)
CORS(app)

# Load your trained model
model = YOLO("best.pt")

API_KEY = "SECRET_API_KEY_1234"

@app.post("/predict")
def predict():
    # Check key
    key = request.headers.get("x-api-key")
    if key != API_KEY:
        return jsonify({"error": "Invalid API Key"}), 403

    # Read uploaded image
    file = request.files['image']
    image_path = "temp.jpg"
    file.save(image_path)

    # Run prediction
    results = model(image_path)
    detections = results[0].tojson()

    return jsonify({"predictions": detections})

app.run(port=5000, debug=True)
