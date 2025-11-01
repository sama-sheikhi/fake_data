from celery import shared_task
from .models import Sensor, RawReading, AggregatedCount
from django.utils import timezone
from datetime import timedelta
from django.db.models import Sum, F
import datetime


@shared_task(name="aggregate_raw_readings")
def aggregate_raw_readings():
    # دریافت رکوردهای پردازش نشده
    unprocessed = RawReading.objects.filter(processed=False).order_by('timestamp')
    if not unprocessed.exists():
        return "No unprocessed readings to aggregate."

    # بدست اوردن تمام سنسورهایی که داده ی پردازش نشده دارند
    sensors = Sensor.objects.filter(raw__in=unprocessed).distinct()
    interval = datetime.timedelta(minutes=15)

    # پردازش برای هر سنسور
    for sensor in sensors:
        sensor_readings = unprocessed.filter(sensor=sensor).order_by('timestamp')

        # گروه بندی رکوردها در بازه های ۱۵ دقیقه ای
        groups={}
        for reading in sensor_readings:
            timestamp = reading.timestamp
            floored_ts = (timestamp - timedelta(
                minutes=timestamp.minute % 15,
                seconds=timestamp.second,
                microseconds=timestamp.microsecond))

            if floored_ts not in groups:
                groups[floored_ts] = {'people_in': 0, 'people_out': 0, 'readings': []}

            groups[floored_ts]['people_in'] += reading.people_in
            groups[floored_ts]['people_out'] += reading.people_out
            groups[floored_ts]['readings'].append(reading)


        # برای هر بازه‌ی زمانی، AggregatedCount بساز یا آپدیت کن
        sorted_starts = sorted(groups.keys())

        for bucket_start in sorted_starts:
            data = groups[bucket_start]

            # پیدا کردن رکورد تجمیعی قبلی
            previous_agg = (AggregatedCount.objects.filter(sensor=sensor,bucket_start__lt=bucket_start).order_by('-bucket_start').first())

            previous_total = previous_agg.total_inside if previous_agg else 0
            total_inside = previous_total + data['people_in'] - data['people_out']

            # ساخت یا اپدیت رکورد AggregatedCount
            AggregatedCount.objects.update_or_create(
                sensor=sensor,
                bucket_start=bucket_start,
                defaults={
                    'people_in': data['people_in'],
                    'people_out': data['people_out'],
                    'total_inside': total_inside,
                }
            )
            to_update = data['readings']
            for r in to_update:
                r.processed = True
            RawReading.objects.bulk_update(to_update, ['processed'])
            print(f"{len(to_update)} readings aggregated for {sensor.name or sensor.sensor_id} at {bucket_start}")

    print(f"Aggregation completed for {len(sensors)} sensors.")
    return "Aggregation completed successfully."



