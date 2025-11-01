from django.contrib import admin
from .models import*
admin.site.register(Sensor)
admin.site.register(RawReading)
admin.site.register(AggregatedCount)
admin.site.register(Prediction)
