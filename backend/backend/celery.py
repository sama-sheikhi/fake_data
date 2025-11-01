from __future__ import absolute_import, unicode_literals
import os
from celery import Celery
from celery.schedules import crontab

# مسیر تنظیمات جنگو
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')

app = Celery('backend')

# خواندن تنظیمات از settings.py با پیشوند CELERY_
app.config_from_object('django.conf:settings', namespace='CELERY')

# بارگذاری تسک‌ها از تمام appهای ثبت‌شده
app.autodiscover_tasks()

# اختیاری - برای تست
@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')




app.conf.beat_schedule = {
    'run-minute-prediction': {
        'task': 'run_prediction',
        'schedule': crontab(minute='*/1'),
    },
}

# app.conf.beat_schedule = {
#     'run-hourly-prediction': {
#         'task': 'run_prediction',
#         'schedule': crontab(minute=0, hour='*'),
#     },
# }