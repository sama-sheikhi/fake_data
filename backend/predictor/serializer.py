from rest_framework import serializers
from .models import *

class SensorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sensor
        fields = '__all__'

class RawReadingSerializer(serializers.ModelSerializer):
    class Meta:
        model = RawReading
        fields = '__all__'

class AggregatedCountSerializer(serializers.ModelSerializer):
    class Meta:
        model = AggregatedCount
        fields = '__all__'

class PredictionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Prediction
        fields = '__all__'

