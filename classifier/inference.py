import io
import torch
import torch.nn.functional as F
from torchvision import transforms, models
from PIL import Image
from django.conf import settings
from . import labels as lbl

_device = torch.device('cpu')
_model = None
_class_names = None

def _load_labels():
    global _class_names
    class_names = getattr(lbl, 'CLASS_NAMES', None)
    if not class_names or not isinstance(class_names, (list, tuple)) or len(class_names) < 2:
        raise RuntimeError("labels.py must define CLASS_NAMES with at least 2 classes.")
    _class_names = list(class_names)

def _build_model(num_classes):
    """
    Builds a ResNet18 head for num_classes.
    """
    model = models.resnet18(weights=None)  # weights=None to avoid download
    in_features = model.fc.in_features
    model.fc = torch.nn.Linear(in_features, num_classes)
    return model

def _load_model():
    global _model, _class_names
    if _model is not None:
        return _model

    if _class_names is None:
        _load_labels()
    num_classes = len(_class_names)

    model_path = settings.MODEL_PATH
    err = None

    # Try TorchScript
    try:
        m = torch.jit.load(model_path, map_location=_device)
        m.eval()
        _model = m
        return _model
    except Exception as e:
        err = e

    # Try full Python model
    try:
        m = torch.load(model_path, map_location=_device)
        if hasattr(m, 'eval'):
            m.eval()
            _model = m
            return _model
    except Exception as e2:
        err = (err, e2)

    # Try state_dict on a fresh resnet18 head
    try:
        m = _build_model(num_classes)
        state = torch.load(model_path, map_location=_device)
        if isinstance(state, dict):
            state_dict = None
            for k in ('state_dict', 'model_state_dict', 'net', 'model'):
                if k in state and isinstance(state[k], dict):
                    state_dict = state[k]
                    break
            if state_dict is None:
                state_dict = state
            m.load_state_dict(state_dict, strict=False)
        m.eval()
        _model = m
        return _model
    except Exception as e3:
        raise RuntimeError(f"Failed to load model from {model_path}: {err} | {e3}")

def _build_transforms():
    return transforms.Compose([
        transforms.Resize(256, interpolation=transforms.InterpolationMode.BILINEAR),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406],
                             std=[0.229, 0.224, 0.225]),
    ])

@torch.inference_mode()
def predict_image(file_bytes: bytes):
    """
    Returns a dictionary:
    {
        "label": raw label or "Not Money",
        "pretty": pretty label for display,
        "confidence": top-1 confidence,
        "top3": list of top-3 {"label": ..., "confidence": ...}
    }
    """
    global _class_names
    model = _load_model()
    if _class_names is None:
        _load_labels()
    class_names = _class_names

    img = Image.open(io.BytesIO(file_bytes)).convert('RGB')
    tfm = _build_transforms()
    x = tfm(img).unsqueeze(0).to(_device)

    logits = model(x)
    probs = F.softmax(logits, dim=1).cpu().numpy()[0]

    # Top-3 predictions
    top3_idx = probs.argsort()[-3:][::-1]
    top3 = []
    for idx in top3_idx:
        raw_label = class_names[idx]
        pretty = getattr(lbl, 'PRETTY_LABELS', {}).get(raw_label, raw_label)
        top3.append({"label": pretty, "confidence": float(probs[idx] * 100.0)})

    # Top-1 prediction
    pred_idx = int(probs.argmax())
    pred_raw = class_names[pred_idx]
    pred_pretty = getattr(lbl, 'PRETTY_LABELS', {}).get(pred_raw, pred_raw)
    confidence = float(probs[pred_idx] * 100.0)

    # Apply threshold logic: <60% => Not Money
    if confidence < 60.0:
        return {
            "label": getattr(lbl, 'NOT_MONEY_KEY', 'Not Money'),
            "pretty": getattr(lbl, 'PRETTY_LABELS', {}).get('Not Money', 'Not a Banknote'),
            "confidence": confidence,
            "top3": top3
        }

    return {
        "label": pred_raw,
        "pretty": pred_pretty,
        "confidence": confidence,
        "top3": top3
    }
