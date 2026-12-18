from rest_framework import filters, mixins, permissions, viewsets
from rest_framework.authtoken.serializers import AuthTokenSerializer
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.exceptions import PermissionDenied
from rest_framework.throttling import ScopedRateThrottle

from . import selectors
from .models import PlantPhoto
from .serializers import PlantPhotoSerializer, PlantSerializer


class PlantViewSet(viewsets.ModelViewSet):
    """Cualquiera lee el catálogo; el resto cae en el permiso global (solo admin)."""

    serializer_class = PlantSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["name"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.AllowAny()]
        return super().get_permissions()

    def get_queryset(self):
        return selectors.plant_list()


class PlantPhotoViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin, viewsets.GenericViewSet):
    """Subir (multipart: plant + image) y borrar fotos. Solo admin, por el permiso global."""

    serializer_class = PlantPhotoSerializer
    queryset = PlantPhoto.objects.all()


class StaffAuthTokenSerializer(AuthTokenSerializer):
    def validate(self, attrs):
        attrs = super().validate(attrs)
        if not attrs["user"].is_staff:
            raise PermissionDenied("Esta cuenta no administra el catálogo.")
        return attrs


class LoginView(ObtainAuthToken):
    # shortcut: el token no vence; si se pierde el teléfono se borra en /admin (Tokens).
    serializer_class = StaffAuthTokenSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"
