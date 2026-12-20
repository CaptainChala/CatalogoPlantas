from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import IdentifyView, LoginView, PlantPhotoViewSet, PlantViewSet

router = DefaultRouter()
router.register("plants", PlantViewSet, basename="plant")
router.register("photos", PlantPhotoViewSet, basename="photo")

urlpatterns = [
    path("login/", LoginView.as_view()),
    path("identify/", IdentifyView.as_view()),
    *router.urls,
]
