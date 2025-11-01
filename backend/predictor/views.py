import json
from .models import Sensor, RawReading
from django.shortcuts import render
from django.http import HttpResponse
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.dateparse import parse_datetime
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from predictor.models import Prediction
from rest_framework.decorators import api_view

# from django.utils import timezone
def ingest(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            sensor_id = data.get('sensor')
            timestamp = parse_datetime(data.get('timestamp'))
            people_in = data.get('people_in',0)
            people_out = data.get('people-outside',0)


            if not sensor_id or not timestamp or not people_in:
                return JsonResponse({"error" : "missing fields"},status=400)

            sensor, _ = Sensor.objects.get_or_create(sensor_id=sensor_id)

            RawReading.objects.create(
                sensor=sensor,
                timestamp=timestamp,
                people_in=people_in,
                people_out=people_out
            )

            return JsonResponse({"message": "data saved successfully!"}, status=201)



        except Exception as e:
            return JsonResponse({"error" : str(e)},status=500)


    return JsonResponse({"error": "Only POST requests allowed"}, status=405)



class  SensorPredictionsAPIView(APIView):
    def get(self, request, sensor_id):
        # گرفتن تمام پیش‌بینی‌های سنسور مشخص
        predictions = Prediction.objects.filter(sensor_id=sensor_id).order_by('-target_time')
        if not predictions.exists():
            return Response({"detail": "No predictions found for this sensor."}, status=status.HTTP_404_NOT_FOUND)


        data = [
            {
                "sensor_id": p.sensor_id,
                "target_time": p.target_time,
                "predicted_count": p.predicted_count
            } for p in predictions
        ]
        return Response(data, status=status.HTTP_200_OK)


# @api_view(['GET'])
# def sensor_predictions(request, sensor_id):
#     try:
#         # آخرین پیش‌بینی‌ها برای سنسور مشخص
#         predictions = Prediction.objects.filter(sensor_id=sensor_id).order_by('-target_time')
#         data = [
#             {
#                 "sensor_id": p.sensor_id,
#                 'target_time': p.target_time,
#                 'predicted_count': p.predicted_count
#             } for p in predictions
#         ]
#     except Exception as e:
#         return JsonResponse({"error" : str(e)},status=500)
#
#     return Response(data, status=status.HTTP_200_OK)