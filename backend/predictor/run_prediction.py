import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
import django
django.setup()
from celery import shared_task
import joblib
import pandas as pd
from predictor.models import AggregatedCount, Prediction
from datetime import timedelta

import logging
import os
from django.conf import settings
logger = logging.getLogger(__name__)


@shared_task(name="run_prediction")
def run_prediction():
    logger.info("==== Celery task started ====")
    print("==== Celery task started ====")
    model = joblib.load("people_counting_model.joblib")
    df = pd.DataFrame.from_records(AggregatedCount.objects.all().order_by('bucket_start').values())
    if df.empty:
        return "No data to predict"

    df['bucket_start'] = pd.to_datetime(df['bucket_start'])
    df = df.sort_values(['sensor_id','bucket_start'])
    # اخرین رکورد هر سنسور را جدا میکنیم
    df_latest = df.groupby('sensor_id').last().reset_index()
    # زمان پیش بینی شده را ۱۵ دقیقه بعد از اخرین زمان موجود محاسبه میکنیم
    future_time = df_latest['bucket_start'] + pd.Timedelta(minutes=15)

    df_future = pd.DataFrame({
        'sensor_id': df_latest['sensor_id'],
        'hour_of_day': future_time.dt.hour,
        'day_of_week': future_time.dt.dayofweek,
        'is_weekend': future_time.dt.dayofweek.isin([5,6]).astype(int),
        'total_inside_lag_1': df_latest['total_inside'],
        'total_inside_lag_2': df_latest['total_inside'].shift(1).fillna(0),
        'total_inside_lag_3': df_latest['total_inside'].shift(2).fillna(0),
        'people_in_lag_1': df_latest['people_in'],
        'people_in_lag_2': df_latest['people_in'].shift(1).fillna(0),
        'people_in_lag_3': df_latest['people_in'].shift(2).fillna(0),
        'people_out_lag_1': df_latest['people_out'],
        'people_out_lag_2': df_latest['people_out'].shift(1).fillna(0),
        'people_out_lag_3': df_latest['people_out'].shift(2).fillna(0),
    })

    features = ['hour_of_day','day_of_week','is_weekend',
                'total_inside_lag_1','total_inside_lag_2','total_inside_lag_3',
                'people_in_lag_1','people_in_lag_2','people_in_lag_3',
                'people_out_lag_1','people_out_lag_2','people_out_lag_3']

    # نتایج پیش بینی رو در یک جدول جدید ذخیره مینیم
    df_future['predicted_count'] = model.predict(df_future[features])

    # یرای هر سنسور یک رکورد پیش بینی میسازیم
    # اگر وجود داشته باشد آپدیت میشود
    # درغیر اینصورت یک رکورد جدید ساخته میشود
    for i, row in df_future.iterrows():
        Prediction.objects.update_or_create(
            sensor_id=row['sensor_id'],
            target_time=future_time[i],
            defaults={'predicted_count': row['predicted_count']}
        )
    logger.info("==== Celery task finished ====")
    return "Prediction completed."



# from celery import shared_task
# import joblib
# import pandas as pd
# from predictor.models import AggregatedCount, Prediction
# from datetime import timedelta
# import logging
# from django.conf import settings
# import os
#
# logger = logging.getLogger(__name__)
#
# @shared_task(name="run_prediction")
# def run_prediction():
#     logger.info("==== Celery task started ====")
#     print("==== Celery task started ====")
#
#     model_path = os.path.join(settings.BASE_DIR, "people_counting_model.joblib")
#     model = joblib.load(model_path)
#
#     df = pd.DataFrame.from_records(AggregatedCount.objects.all().order_by('bucket_start').values())
#     if df.empty:
#         logger.info("No data to predict")
#         return "No data to predict"
#     # اخرین رکورد هر سنسور را جدا میکنیم
#     df['bucket_start'] = pd.to_datetime(df['bucket_start'])
#     # زمان پیش بینی شده را ۱۵ دقیقه بعد از اخرین زمان موجود محاسبه میکنیم
#     df = df.sort_values(['sensor_id', 'bucket_start'])
#
#     df_latest = df.groupby('sensor_id').last().reset_index()
#     future_time = df_latest['bucket_start'] + pd.Timedelta(minutes=15)
#
#     df_future = pd.DataFrame({
#         'sensor_id': df_latest['sensor_id'],
#         'hour_of_day': future_time.dt.hour,
#         'day_of_week': future_time.dt.dayofweek,
#         'is_weekend': future_time.dt.dayofweek.isin([5, 6]).astype(int),
#         'total_inside_lag_1': df_latest['total_inside'],
#         'total_inside_lag_2': df_latest['total_inside'].shift(1).fillna(0),
#         'total_inside_lag_3': df_latest['total_inside'].shift(2).fillna(0),
#         'people_in_lag_1': df_latest['people_in'],
#         'people_in_lag_2': df_latest['people_in'].shift(1).fillna(0),
#         'people_in_lag_3': df_latest['people_in'].shift(2).fillna(0),
#         'people_out_lag_1': df_latest['people_out'],
#         'people_out_lag_2': df_latest['people_out'].shift(1).fillna(0),
#         'people_out_lag_3': df_latest['people_out'].shift(2).fillna(0),
#     })
#
#     features = [
#         'hour_of_day', 'day_of_week', 'is_weekend',
#         'total_inside_lag_1', 'total_inside_lag_2', 'total_inside_lag_3',
#         'people_in_lag_1', 'people_in_lag_2', 'people_in_lag_3',
#         'people_out_lag_1', 'people_out_lag_2', 'people_out_lag_3'
#     ]
#
#     df_future['predicted_count'] = model.predict(df_future[features])
#
#     for i, row in df_future.iterrows():
#         Prediction.objects.update_or_create(
#             sensor_id=row['sensor_id'],
#             target_time=future_time[i],
#             defaults={'predicted_count': row['predicted_count']}
#         )
#
#     logger.info("==== Celery task finished ====")
#     return "Prediction completed."
