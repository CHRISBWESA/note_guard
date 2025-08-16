import os
from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.utils.crypto import get_random_string

from .forms import ImageUploadForm
from .inference import predict_image

def index_view(request):
    form = ImageUploadForm()
    return render(request, 'index.html', {'form': form})

def _save_upload(file):
    # Save to /media/uploads/<random>_<original_name>
    upload_dir = os.path.join(settings.MEDIA_ROOT, 'uploads')
    os.makedirs(upload_dir, exist_ok=True)
    fname = f"{get_random_string(12)}_{file.name}"
    fpath = os.path.join(upload_dir, fname)
    with open(fpath, 'wb+') as dest:
        for chunk in file.chunks():
            dest.write(chunk)
    return fpath, settings.MEDIA_URL + 'uploads/' + fname

def upload_view(request):
    """
    Fallback HTML form POST -> renders result.html
    """
    if request.method != 'POST':
        return redirect('index')

    form = ImageUploadForm(request.POST, request.FILES)
    if not form.is_valid():
        return render(request, 'index.html', {'form': form, 'errors': form.errors})

    file = form.cleaned_data['image']
    path, url = _save_upload(file)

    with open(path, 'rb') as f:
        result = predict_image(f.read())

    # Use the dictionary returned from predict_image()
    not_banknote = result['label'] == 'Not Money'
    final_label = result['pretty'] if not not_banknote else "Not a banknote."

    ctx = {
        'image_url': url,
        'label': final_label,
        'confidence': round(result['confidence'], 2),
        'top3': result['top3'],
        'raw_confidence': result['confidence'],
        'not_banknote': not_banknote,
    }
    return render(request, 'result.html', ctx)

@csrf_exempt
def api_predict(request):
    if request.method != 'POST':
        return HttpResponseBadRequest('POST only.')

    file = request.FILES.get('image')
    if not file:
        return HttpResponseBadRequest('Missing "image" file.')

    # manual size + ext validation
    if file.size > settings.MAX_UPLOAD_SIZE_BYTES:
        return HttpResponseBadRequest('File too large. Max 5 MB.')
    _, ext = os.path.splitext(file.name.lower())
    if ext not in settings.ALLOWED_IMAGE_EXTS:
        return HttpResponseBadRequest('Unsupported file type. Use JPG, JPEG, PNG, or WEBP.')

    # Save upload
    fpath, furl = _save_upload(file)

    with open(fpath, 'rb') as f:
        result = predict_image(f.read())

    not_banknote = result['label'] == 'Not Money'
    final_label = result['pretty'] if not not_banknote else "Not a banknote."

    data = {
        "label": final_label,
        "confidence": round(float(result['confidence']), 2),
        "top3": [{"label": x["label"], "confidence": round(float(x["confidence"]), 2)} for x in result['top3']],
        "image_url": furl,
    }
    return JsonResponse(data)
