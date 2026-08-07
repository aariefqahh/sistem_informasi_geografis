from rest_framework import serializers
from .models import Geometri

class GeometriSerializer(serializers.ModelSerializer):
    class Meta:
        model = Geometri
        fields = "__all__"