"""Cliente mínimo de Pl@ntNet (my.plantnet.org): gratis hasta 500 identificaciones al día."""
import json
import logging
import urllib.error
import urllib.parse
import urllib.request
from uuid import uuid4

from django.conf import settings

URL = "https://my-api.plantnet.org/v2/identify/all"
logger = logging.getLogger(__name__)


class PlantNetError(Exception):
    """Pl@ntNet no respondió o rechazó la consulta (key, cuota, red)."""


def identify(jpeg: bytes) -> dict | None:
    """Mejor coincidencia para la foto, o None si Pl@ntNet no reconoce ninguna planta."""
    boundary = uuid4().hex
    body = b"".join([
        f'--{boundary}\r\nContent-Disposition: form-data; name="images"; filename="foto.jpg"\r\n'.encode(),
        b"Content-Type: image/jpeg\r\n\r\n",
        jpeg,
        f"\r\n--{boundary}--\r\n".encode(),
    ])
    # La key va en la URL porque así lo pide Pl@ntNet: por eso los errores nunca se loguean con la URL.
    query = urllib.parse.urlencode({"api-key": settings.PLANTNET_API_KEY, "lang": "es", "nb-results": 1})
    request = urllib.request.Request(
        f"{URL}?{query}", data=body, headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            results = json.load(response)["results"]
        if not results:
            return None
        species = results[0]["species"]
        return {
            # El nombre común en español es el que escribiría la tienda; si no hay, el científico.
            "name": (species["commonNames"] or [species["scientificNameWithoutAuthor"]])[0],
            "scientific_name": species["scientificNameWithoutAuthor"],
            "score": round(results[0]["score"], 2),
        }
    except urllib.error.HTTPError as error:
        if error.code == 404:  # Pl@ntNet responde 404 cuando no ve ninguna planta en la foto
            return None
        logger.warning("Pl@ntNet respondió %s", error.code)
        raise PlantNetError from None
    except (urllib.error.URLError, TimeoutError, KeyError, TypeError, ValueError) as error:
        logger.warning("Pl@ntNet falló: %s", type(error).__name__)
        raise PlantNetError from None
