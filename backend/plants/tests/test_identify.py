import io
import json
import urllib.error
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from rest_framework.test import APITestCase

from plants.tests.test_admin_api import phone_photo

MONSTERA = {
    "results": [
        {
            "score": 0.8734,
            "species": {"scientificNameWithoutAuthor": "Monstera deliciosa", "commonNames": ["Costilla de Adán"]},
        }
    ]
}


@override_settings(PLANTNET_API_KEY="key-de-prueba")
@mock.patch("plants.plantnet.urllib.request.urlopen")
class IdentifyTests(APITestCase):
    def setUp(self):
        self.admin = get_user_model().objects.create_user("mama", password="clave-larga-1", is_staff=True)

    def identify(self):
        image = SimpleUploadedFile("IMG_1.jpg", phone_photo(), content_type="image/jpeg")
        return self.client.post("/api/identify/", {"image": image})

    def test_suggests_the_common_name_and_sends_the_photo_without_gps(self, urlopen):
        urlopen.return_value = io.BytesIO(json.dumps(MONSTERA).encode())
        self.client.force_authenticate(self.admin)

        response = self.identify()

        self.assertEqual(
            response.json(), {"name": "Costilla de Adán", "scientific_name": "Monstera deliciosa", "score": 0.87}
        )
        sent = urlopen.call_args.args[0]
        self.assertIn("api-key=key-de-prueba", sent.full_url)
        self.assertNotIn(b"Exif", sent.data)

    def test_no_plant_in_the_photo_is_a_404_with_a_message(self, urlopen):
        urlopen.side_effect = urllib.error.HTTPError("url", 404, "Species not found", None, None)
        self.client.force_authenticate(self.admin)

        response = self.identify()

        self.assertEqual(response.status_code, 404)
        self.assertIn("No reconocimos", response.json()["detail"])

    def test_plantnet_down_is_a_503_and_only_admins_can_ask(self, urlopen):
        urlopen.side_effect = urllib.error.HTTPError("url", 429, "Too Many Requests", None, None)
        self.assertEqual(self.identify().status_code, 401)  # anónimo: ni llega a Pl@ntNet
        urlopen.assert_not_called()

        self.client.force_authenticate(self.admin)
        self.assertEqual(self.identify().status_code, 503)
