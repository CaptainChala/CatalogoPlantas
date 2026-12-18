import io
import shutil
import tempfile

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image
from rest_framework.test import APITestCase

from plants.models import Plant, PlantPhoto
from plants.validators import MAX_IMAGE_BYTES, validate_image_size

TMP_MEDIA = tempfile.mkdtemp()


def fake_image(name="foto.png") -> SimpleUploadedFile:
    buf = io.BytesIO()
    Image.new("RGB", (10, 10), "green").save(buf, "PNG")
    return SimpleUploadedFile(name, buf.getvalue(), content_type="image/png")


@override_settings(MEDIA_ROOT=TMP_MEDIA)
class PlantApiTests(APITestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TMP_MEDIA, ignore_errors=True)

    def make_plant(self, **kw) -> Plant:
        plant = Plant.objects.create(**{"name": "Monstera", "price": 15000, **kw})
        PlantPhoto.objects.create(plant=plant, image=fake_image())
        return plant

    def test_list_is_public_and_includes_photos(self):
        self.make_plant()
        res = self.client.get("/api/plants/")
        self.assertEqual(res.status_code, 200)
        plant = res.json()["results"][0]
        self.assertEqual(plant["name"], "Monstera")
        self.assertEqual(plant["price"], 15000)
        self.assertTrue(plant["photos"][0]["image"].startswith("http://testserver/media/plants/"))

    def test_available_plants_come_first(self):
        self.make_plant(name="Agotada", is_available=False)
        self.make_plant(name="Disponible")
        names = [p["name"] for p in self.client.get("/api/plants/").json()["results"]]
        self.assertEqual(names, ["Disponible", "Agotada"])

    def test_list_has_no_n_plus_one(self):
        for i in range(5):
            self.make_plant(name=f"P{i}")
        # count (paginación) + plantas + fotos, sin importar cuántas plantas haya.
        with self.assertNumQueries(3):
            self.client.get("/api/plants/")

    def test_detail_and_404(self):
        plant = self.make_plant()
        self.assertEqual(self.client.get(f"/api/plants/{plant.id}/").status_code, 200)
        self.assertEqual(self.client.get("/api/plants/999/").status_code, 404)

    def test_anonymous_cannot_write(self):
        res = self.client.post("/api/plants/", {"name": "Hack", "price": 1})
        self.assertIn(res.status_code, (401, 403, 405))
        self.assertFalse(Plant.objects.filter(name="Hack").exists())


class ImageValidatorTests(APITestCase):
    def test_rejects_images_over_limit(self):
        big = SimpleUploadedFile("big.jpg", b"x" * (MAX_IMAGE_BYTES + 1))
        with self.assertRaises(ValidationError):
            validate_image_size(big)

    def test_accepts_images_under_limit(self):
        validate_image_size(fake_image())
