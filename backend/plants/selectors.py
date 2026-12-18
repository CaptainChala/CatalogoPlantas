"""Lecturas de plantas. Las vistas no arman querysets: piden aquí (una sola responsabilidad)."""
from django.db.models import QuerySet

from .models import Plant


def plant_list() -> QuerySet[Plant]:
    # prefetch: 1 query para todas las fotos en vez de 1 por planta (N+1).
    return Plant.objects.prefetch_related("photos")
