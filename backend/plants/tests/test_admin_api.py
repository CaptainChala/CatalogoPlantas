import io
import shutil
import tempfile
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from plants.images import MAX_SIDE
from plants.models import Plant, PlantPhoto

TMP_MEDIA = tempfile.mkdtemp()
GPS_IFD = 0x8825


def phone_photo() -> bytes:
    """Foto como la de un celular: grande, acostada (orientación 6) y con GPS."""
    exif = Image.Exif()
    exif[0x0112] = 6
    exif[GPS_IFD] = {1: "S", 2: (33.0, 26.0, 0.0)}
    buf = io.BytesIO()
    Image.new("RGB", (2000, 1000), "green").save(buf, "JPEG", exif=exif)
    return buf.getvalue()


@override_settings(MEDIA_ROOT=TMP_MEDIA)
class AdminApiTests(APITestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TMP_MEDIA, ignore_errors=True)

    def setUp(self):
        cache.clear()  # el contador de intentos de login vive en la caché
        users = get_user_model().objects
        self.admin = users.create_user("mama", password="clave-larga-1", is_staff=True)
        self.customer = users.create_user("cliente", password="clave-larga-1")

    def auth(self, user):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {Token.objects.get_or_create(user=user)[0].key}")

    def upload(self, plant, content):
        image = SimpleUploadedFile("IMG_1.jpg", content, content_type="image/jpeg")
        return self.client.post("/api/photos/", {"plant": plant.id, "image": image})

    def test_login_only_for_staff(self):
        def login(user, password):
            return self.client.post("/api/login/", {"username": user, "password": password})

        self.assertIn("token", login("mama", "clave-larga-1").json())
        self.assertEqual(login("mama", "mala").status_code, 400)
        self.assertEqual(login("cliente", "clave-larga-1").status_code, 403)

    def test_login_is_throttled(self):
        codes = [self.client.post("/api/login/", {"username": "mama", "password": "x"}).status_code for _ in range(11)]
        self.assertEqual(codes[-2:], [400, 429])

    def test_admin_creates_edits_and_deletes(self):
        self.auth(self.admin)
        res = self.client.post("/api/plants/", {"name": "Pothos", "price": 5000}, format="json")
        self.assertEqual(res.status_code, 201)
        url = f"/api/plants/{res.json()['id']}/"
        self.assertEqual(self.client.patch(url, {"price": -1}, format="json").status_code, 400)
        self.assertEqual(self.client.patch(url, {"price": 6000}, format="json").json()["price"], 6000)
        self.assertEqual(self.client.delete(url).status_code, 204)

    def test_non_admins_cannot_write(self):
        plant = Plant.objects.create(name="Cactus", price=1000)
        photo = PlantPhoto.objects.create(plant=plant, image=SimpleUploadedFile("a.jpg", phone_photo()))
        for user, expected in ((None, 401), (self.customer, 403)):
            self.client.credentials()
            if user:
                self.auth(user)
            url = f"/api/plants/{plant.id}/"
            self.assertEqual(self.client.post("/api/plants/", {"name": "x", "price": 1}).status_code, expected)
            self.assertEqual(self.client.put(url, {"name": "x", "price": 1}).status_code, expected)
            self.assertEqual(self.client.patch(url, {"price": 1}).status_code, expected)
            self.assertEqual(self.client.delete(url).status_code, expected)
            self.assertEqual(self.upload(plant, phone_photo()).status_code, expected)
            self.assertEqual(self.client.delete(f"/api/photos/{photo.id}/").status_code, expected)

    def test_photo_is_cleaned_and_its_file_deleted(self):
        self.auth(self.admin)
        plant = Plant.objects.create(name="Cactus", price=1000)
        res = self.upload(plant, phone_photo())
        self.assertEqual(res.status_code, 201, res.content)
        path = Path(PlantPhoto.objects.get().image.path)
        with Image.open(path) as saved:
            self.assertEqual(saved.size, (MAX_SIDE // 2, MAX_SIDE))  # derecha y achicada
            self.assertFalse(saved.getexif().get_ifd(GPS_IFD))
        # Borrar la planta arrastra la foto y su archivo.
        with self.captureOnCommitCallbacks(execute=True):
            self.client.delete(f"/api/plants/{plant.id}/")
        self.assertFalse(path.exists())

    def test_rejects_files_that_are_not_complete_images(self):
        self.auth(self.admin)
        plant = Plant.objects.create(name="Cactus", price=1000)
        self.assertEqual(self.upload(plant, b"<script>").status_code, 400)
        self.assertEqual(self.upload(plant, phone_photo()[:3000]).status_code, 400)
        self.assertFalse(PlantPhoto.objects.exists())

    def test_search_by_name(self):
        Plant.objects.create(name="Monstera", price=1)
        Plant.objects.create(name="Cactus", price=1)
        names = [p["name"] for p in self.client.get("/api/plants/?search=mons").json()["results"]]
        self.assertEqual(names, ["Monstera"])
