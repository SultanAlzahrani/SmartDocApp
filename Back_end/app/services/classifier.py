# This is Black only 
# app/services/classifier.py

import torch
from torchvision import models, transforms
from PIL import Image
from pdf2image import convert_from_path
import os
from app.utils.paths import MODEL_PATH, CLASS_NAMES

# Path to Poppler for Windows PDF rendering
POPPLER_PATH = r"C:\Libraries\poppler-24.08.0\Library\bin"
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Load and prepare the model
def load_model():
    model = models.resnet50(pretrained=False)
    model.fc = torch.nn.Linear(model.fc.in_features, len(CLASS_NAMES))
    model.load_state_dict(torch.load(MODEL_PATH, map_location=device))
    model.to(device)
    model.eval()
    return model

model = load_model()

# Define transform (must match training pipeline)
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406],  # ✅ Only if used during training
                         std=[0.229, 0.224, 0.225])
])

# Preprocess any input file (PDF, TIFF, PNG, etc.)
def preprocess_image(image_path):
    ext = os.path.splitext(image_path)[1].lower()

    if ext == ".pdf":
        images = convert_from_path(
            image_path,
            poppler_path=POPPLER_PATH,
            first_page=1,
            last_page=1,
            dpi=300
        )
        if not images:
            raise ValueError("No image found in PDF")
        image = images[0]
    else:
        image = Image.open(image_path)

    # Force grayscale to match training, then expand to 3-channel RGB
    image = image.convert("L").convert("RGB")

    return transform(image).unsqueeze(0).to(device)

# Run classification
def classify_file(file_path):
    try:
        image_tensor = preprocess_image(file_path)
        with torch.no_grad():
            output = model(image_tensor)
            confidence, predicted = torch.max(torch.softmax(output, dim=1), 1)
            predicted_class = CLASS_NAMES[predicted.item()]
            print(f"[INFO] File: {file_path}")
            print(f"[INFO] Prediction: {predicted_class}, Confidence: {confidence.item():.2f}")
            return {
                "class": predicted_class,
                "confidence": confidence.item()
            }
    except Exception as e:
        print(f"[ERROR] Failed to classify {file_path}: {e}")
        return {
            "class": "Unclassified",
            "confidence": 0.0,
            "error": str(e)
        }



