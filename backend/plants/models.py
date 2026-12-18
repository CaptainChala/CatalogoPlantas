from django.db import models, transaction
from django.db.models.signals import post_delete
from django.dispatch import receiver

from .images import clean_photo
from .validators import validate_image_decodes, validate_image_size


class Plant(models.Model):
    name = models.CharField("nombre", max_length=120)
    description = models.TextField("descripción", blank=True)
    care = models.TextField("cuidados", blank=True, help_text="Riego, luz, tamaño de maceta…")
    # CLP no tiene decimales: entero evita errores de redondeo con float.
    price = models.PositiveIntegerField("precio (CLP)")
    is_available = models.BooleanField("disponible", default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-is_available", "-created_at"]
        verbose_name = "planta"

    def __str__(self) -> str:
        return self.name


class PlantPhoto(models.Model):
    plant = models.ForeignKey(Plant, related_name="photos", on_delete=models.CASCADE)
    # shortcut: reemplazar una foto en /admin deja el archivo viejo en disco; limpiar con un comando si molesta.
    image = models.ImageField(
        "foto", upload_to="plants/%Y/%m/", validators=[validate_image_size, validate_image_decodes]
    )
    position = models.PositiveSmallIntegerField("orden", default=0)

    class Meta:
        ordering = ["position", "id"]
        verbose_name = "foto"

    def __str__(self) -> str:
        return f"{self.plant} #{self.position}"

    def save(self, *args, **kwargs):
        # En el modelo para que valga igual si la foto llega por la app o por /admin.
        if self.image and not self.image._committed:
            self.image = clean_photo(self.image)
        super().save(*args, **kwargs)


@receiver(post_delete, sender=PlantPhoto)
def delete_photo_file(instance: PlantPhoto, **kwargs) -> None:
    # on_commit: si la transacción falla, la fila vuelve y su archivo debe seguir ahí.
    transaction.on_commit(lambda: instance.image.delete(save=False))
