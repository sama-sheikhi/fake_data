from django.db import models

class Sensor(models.Model):
    sensor_id = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200, blank=True, null=True)

class RawReading(models.Model):
    sensor = models.ForeignKey(Sensor, on_delete=models.CASCADE, related_name="raw")
    processed = models.BooleanField(default=False)
    timestamp = models.DateTimeField()
    people_in = models.IntegerField(default=0)
    people_out = models.IntegerField(default=0)

class AggregatedCount(models.Model):
    sensor = models.ForeignKey(Sensor, on_delete=models.CASCADE, related_name="aggregated")
    bucket_start = models.DateTimeField()   # e.g. minute/hour bucket start
    people_in = models.IntegerField(default=0)
    people_out = models.IntegerField(default=0)
    total_inside = models.IntegerField(default=0)  # optional cumulative

    class Meta:
        unique_together = ("sensor", "bucket_start")

class Prediction(models.Model):
    sensor = models.ForeignKey(Sensor, on_delete=models.CASCADE)
    target_time = models.DateTimeField()     # time being predicted
    predicted_count = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)
