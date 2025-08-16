from django import forms
from django.conf import settings
import os

class ImageUploadForm(forms.Form):
    image = forms.ImageField(required=True)

    def clean_image(self):
        img = self.cleaned_data['image']
        # size check
        if img.size > settings.MAX_UPLOAD_SIZE_BYTES:
            raise forms.ValidationError('File too large. Max 5 MB.')
        # extension check
        _, ext = os.path.splitext(img.name.lower())
        if ext not in settings.ALLOWED_IMAGE_EXTS:
            raise forms.ValidationError('Unsupported file type. Use JPG, JPEG, PNG, or WEBP.')
        return img
