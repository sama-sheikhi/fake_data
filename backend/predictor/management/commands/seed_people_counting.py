from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from predictor.models import Sensor, RawReading
import random

class Command(BaseCommand):
    # توضیح کوتاه دستور که وقتی python manage.py help بزنیم شون داده میشه
    help = "Seed the database with sample sensors and RawReading data for the past 24 hours."

    # تابع اصلی که هنگام اجرای دستور اجرا میشود
    def handle(self, *args, **kwargs):
        # self.stdout.write>>چاپ خروجی در ترمینال
        # self.style.SUCCESS>>متن سبز رنگ برای نمایش موفقیت‌آمیز بودن کا
        self.stdout.write(self.style.SUCCESS("=== Starting People Counting Data Seeding ==="))

        # ساخت سنسورهای نمونه
        sensors_data = [
            {"sensor_id": "S01", "name": "ورودی اصلی فروشگاه"},
            {"sensor_id": "S02", "name": "درب خروجی"},
        ]

        sensors = []
        for data in sensors_data:
            sensor, created = Sensor.objects.get_or_create(
                sensor_id=data["sensor_id"],
                defaults={"name": data["name"]}
            )
            sensors.append(sensor)
            if created:
                self.stdout.write(self.style.SUCCESS(f"Sensor created: {sensor.name}"))
            else:
                self.stdout.write(self.style.WARNING(f"Sensor already exists: {sensor.name}"))


        #  تولید داده‌های ۲۴ ساعت گذشته (هر دقیقه یک رکورد)
        # زمان فعلی
        now = timezone.now()
        # زمان شروع که ۲۴ ساعت قبل است
        start_time = now - timedelta(hours=24)
        # شمارش تعداد رکورد هایی که تولید میکنیم
        total_created = 0
        # لیستی که رکوردهای RawReading را در آن ذخیره میکنیم تا با bulk create به دیتابیس اضافه بشه
        readings_to_create = []

        current_time = start_time
        while current_time < now:
            for sensor in sensors:
                readings_to_create.append(
                    RawReading(
                        sensor=sensor,
                        timestamp=current_time,
                        people_in=random.randint(0, 5),
                        people_out=random.randint(0, 5)
                    )
                )
                total_created += 1
            # رفتن به دقیقه بعدی
            current_time += timedelta(minutes=1)

        # ذخیره تمام رکوردها
        RawReading.objects.bulk_create(readings_to_create)

        self.stdout.write(self.style.SUCCESS(f"Finished! {total_created} RawReading records created."))
