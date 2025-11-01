from django.urls import path,include
from .views import *

urlpatterns = [
    path('api/ingest/', ingest, name='ingest'),
    path('api/predictor/sensors/<int:sensor_id>/predictions/',SensorPredictionsAPIView.as_view(), name='sensor-predictions'),

]

