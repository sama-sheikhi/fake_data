import random
import logging
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from datetime import timedelta
from .models import Sensor, RawReading

# یک logger برای نمایش بهتر خروجی تعریف می‌کنیم
logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Seeds the database with sample raw data for the people counting prediction project.'

    @transaction.atomic
    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS("--- Starting People Counting Data Seeding Script for Prediction Task ---"))

        # self.stdout.write>>چاپ خروجی در ترمینال
        # self.style.SUCCESS>>متن سبز رنگ برای نمایش موفقیت‌آمیز بودن کا
        # --- ۱. پاک کردن داده‌های قدیمی برای شروع تمیز ---
        self.stdout.write("    -> Deleting old sensor data...")
        RawReading.objects.all().delete()
        Sensor.objects.all().delete()

        # --- ۲. ساخت سنسورهای نمونه ---
        self.stdout.write("    -> Creating sample sensors...")
        sensors = [
            Sensor.objects.create(sensor_id='STORE-ENTRANCE-01', name='ورودی اصلی فروشگاه'),
            Sensor.objects.create(sensor_id='STORE-EXIT-01', name='خروجی اصلی فروشگاه'),
            Sensor.objects.create(sensor_id='FLOOR2-ELEVATOR', name='آسانسور طبقه دوم'),
        ]
        self.stdout.write(f"    {len(sensors)} sensors created.")

        # --- ۳. تولید داده‌های خام (RawReading) برای ۷ روز گذشته ---
        self.stdout.write("    -> Generating historical raw readings for the past 7 days...")
        # لیستی برای ذخیره رکوردهای جدید
        raw_readings_to_create = []
        now = timezone.now()
        
        # حلقه برای هر سنسور
        for sensor in sensors:
            # حلقه برای هر روز در ۷ روز گذشته
            for day_offset in range(7):
                # حلقه برای هر دقیقه در یک روز (1440 دقیقه)
                for minute_offset in range(24 * 60):
                    # محاسبه زمان دقیق برای این رکورد
                    timestamp = now - timedelta(days=day_offset, minutes=minute_offset)

                    # شبیه‌سازی الگوی ترافیک روزانه (اوج تردد در ظهر و عصر)
                    hour = timestamp.hour
                    if 8 <= hour < 22: # فروشگاه باز است
                        if 12 <= hour < 14 or 17 <= hour < 20: # ساعات اوج
                            people_in = random.randint(0, 10)
                            people_out = random.randint(0, 8)
                        else: # ساعات عادی
                            people_in = random.randint(0, 4)
                            people_out = random.randint(0, 3)
                    else: # فروشگاه بسته است
                        people_in = 0
                        people_out = random.randint(0, 1) # شاید نظافتچی‌ها

                    raw_readings_to_create.append(
                        RawReading(
                            sensor=sensor,
                            timestamp=timestamp,
                            people_in=people_in,
                            people_out=people_out
                        )
                    )
        
        # ذخیره تمام رکوردها در دیتابیس با یک کوئری
        RawReading.objects.bulk_create(raw_readings_to_create)

        self.stdout.write(self.style.SUCCESS(f"    Successfully created {len(raw_readings_to_create)} raw reading records."))
        self.stdout.write(self.style.SUCCESS("\n✨ People counting data seeding is complete. The intern can now start Phase 2 (Data Aggregation). ✨"))