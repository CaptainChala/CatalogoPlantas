from django.core.exceptions import ValidationError
from PIL import Image

MAX_IMAGE_BYTES = 5 * 1024 * 1024


def validate_image_size(image) -> None:
    if image.size > MAX_IMAGE_BYTES:
        raise ValidationError("La foto pesa más de 5 MB.")


def validate_image_decodes(image) -> None:
    # ImageField solo revisa la cabecera; una foto cortada a la mitad pasaría igual.
    try:
        image.seek(0)
        Image.open(image).load()
        image.seek(0)
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError) as error:
        raise ValidationError("La foto está dañada o no se puede leer.") from error
