# backend/fingerprint_api/utils.py
import io
import torch
from torchvision import transforms, models
from PIL import Image

MODEL_PATH = "model.pth"  # ensure backend/model.pth exists

device = torch.device('cpu')
_loaded = None

def load_model():
    global _loaded
    if _loaded is not None:
        return _loaded
    checkpoint = torch.load(MODEL_PATH, map_location=device)
    classes = checkpoint.get('classes')
    model = models.resnet18(pretrained=False)
    num_ftrs = model.fc.in_features
    model.fc = torch.nn.Linear(num_ftrs, len(classes))
    model.load_state_dict(checkpoint['model_state_dict'])
    model.eval()
    _loaded = (model, classes)
    return _loaded

def preprocess_image_bytes(image_bytes, img_size=224):
    img = Image.open(io.BytesIO(image_bytes)).convert('RGB')
    tf = transforms.Compose([
        transforms.Resize((img_size,img_size)),
        transforms.ToTensor(),
        transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])
    ])
    return tf(img).unsqueeze(0)

def predict_from_bytes(image_bytes):
    model, classes = load_model()
    tensor = preprocess_image_bytes(image_bytes)
    with torch.no_grad():
        out = model(tensor)
        _, idx = torch.max(out, 1)
    return classes[idx.item()]
