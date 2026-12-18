from rest_framework import serializers

from .models import Plant, PlantPhoto


class PlantPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlantPhoto
        fields = ["id", "plant", "image"]
        extra_kwargs = {"plant": {"write_only": True}}


class PlantSerializer(serializers.ModelSerializer):
    photos = PlantPhotoSerializer(many=True, read_only=True)

    class Meta:
        model = Plant
        fields = ["id", "name", "description", "care", "price", "is_available", "photos"]
