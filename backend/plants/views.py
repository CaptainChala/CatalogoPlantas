from django.conf import settings
from rest_framework import filters, mixins, permissions, serializers, viewsets
from rest_framework.authtoken.serializers import AuthTokenSerializer
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from . import plantnet, selectors
from .images import clean_photo
from .models import PlantPhoto
from .serializers import PlantPhotoSerializer, PlantSerializer
from .validators import validate_image_decodes, validate_image_size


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


class IdentifySerializer(serializers.Serializer):
    image = serializers.ImageField(validators=[validate_image_size, validate_image_decodes])


class IdentifyView(APIView):
    """Sugiere el nombre de la planta de una foto (multipart: image). Solo admin, por el permiso global."""

    def post(self, request):
        if not settings.PLANTNET_API_KEY:
            return Response({"detail": "La identificación de plantas no está configurada."}, status=503)
        serializer = IdentifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            # clean_photo le saca el EXIF: la foto sale a un tercero y no debe llevar el GPS de la casa.
            match = plantnet.identify(clean_photo(serializer.validated_data["image"]).read())
        except plantnet.PlantNetError:
            return Response({"detail": "No se pudo consultar ahora. Intenta en un rato."}, status=503)
        if match is None:
            return Response({"detail": "No reconocimos la planta. Prueba con una foto más de cerca."}, status=404)
        return Response(match)
