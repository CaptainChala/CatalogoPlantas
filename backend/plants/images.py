import io
from uuid import uuid4

from django.core.files.base import ContentFile
from PIL import Image, ImageOps

MAX_SIDE = 1600


def clean_photo(file) -> ContentFile:
    """Reescribe la foto: más liviana, derecha y sin EXIF (que trae el GPS de la casa)."""
    image = ImageOps.exif_transpose(Image.open(file)).convert("RGB")
    image.thumbnail((MAX_SIDE, MAX_SIDE))
    out = io.BytesIO()
    image.save(out, "JPEG", quality=85, exif=b"")
    return ContentFile(out.getvalue(), name=f"{uuid4().hex}.jpg")
