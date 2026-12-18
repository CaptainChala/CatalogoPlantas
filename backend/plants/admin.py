from django.contrib import admin
from django.utils.html import format_html

from .models import Plant, PlantPhoto


class PlantPhotoInline(admin.TabularInline):
    model = PlantPhoto
    extra = 3
    fields = ["preview", "image", "position"]
    readonly_fields = ["preview"]

    @admin.display(description="vista previa")
    def preview(self, photo: PlantPhoto) -> str:
        return format_html('<img src="{}" style="height:80px">', photo.image.url) if photo.image else "—"


@admin.register(Plant)
class PlantAdmin(admin.ModelAdmin):
    list_display = ["name", "price", "is_available", "created_at"]
    list_editable = ["is_available"]
    search_fields = ["name"]
    inlines = [PlantPhotoInline]
