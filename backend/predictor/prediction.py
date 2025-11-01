import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()
import matplotlib
matplotlib.use('TkAgg')
# # matplotlib.use('macosx')
import matplotlib.pyplot as plt
# %matplotlib inline
import numpy as np
import scipy.stats as st
import seaborn as sns
import joblib
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import pandas as pd
from predictor.models import AggregatedCount
# -----------------------------------------------upload data----------------------------------------------------------
records = AggregatedCount.objects.all().order_by('bucket_start')
df = pd.DataFrame.from_records(records.values())
# -----------------------------------------------make new features------------------------------------------------------
df['bucket_start'] = pd.to_datetime(df['bucket_start'])
df['hour_of_day'] = df['bucket_start'].dt.hour
df['day_of_week'] = df['bucket_start'].dt.dayofweek
# id sunday/monday>>1 else>>0
# astype >> 0 or 1 (boolean)
df['is_weekend'] = df['day_of_week'].isin([5,6]).astype(int)

df = df.sort_values(['sensor_id', 'bucket_start'])

lags = [1, 2, 3]
for lag in lags:
    df[f'total_inside_lag_{lag}'] = df.groupby('sensor_id')['total_inside'].shift(lag)
    df[f'people_in_lag_{lag}'] = df.groupby('sensor_id')['people_in'].shift(lag)
    df[f'people_out_lag_{lag}'] = df.groupby('sensor_id')['people_out'].shift(lag)

# df['target_total_inside'] = df['total_inside'].shift(-1)
df['target_total_inside'] = df.groupby('sensor_id')['total_inside'].shift(-1)
df = df.dropna()

features = ['hour_of_day','day_of_week','is_weekend'] + \
               [f'total_inside_lag_{lag}' for lag in lags] + \
               [f'people_in_lag_{lag}' for lag in lags] + \
               [f'people_out_lag_{lag}' for lag in lags]
X= df[features]
Y= df['target_total_inside']

train_size = int(len(df) * 0.8)
X_train, X_test = X.iloc[:train_size], X.iloc[train_size:]
Y_train, Y_test = Y.iloc[:train_size], Y.iloc[train_size:]
# ---------------------------------------------------plots--------------------------------------------------------------
plt.figure(figsize=(8,5))
sns.histplot(df['total_inside'], bins=30, kde=True)
plt.title("Histogram of Total Inside")
plt.xlabel("Total Inside")
plt.ylabel("Frequency")
plt.show()

plt.figure(figsize=(10,5))
sns.lineplot(x='hour_of_day', y='total_inside', data=df, estimator='mean')
plt.title("Average Total Inside by Hour of Day")
plt.xlabel("Hour of Day")
plt.ylabel("Average Total Inside")
plt.show()

plt.figure(figsize=(8,5))
sns.boxplot(x='day_of_week', y='total_inside', data=df)
plt.title("Distribution of Total Inside by Day of Week")
plt.xlabel("Day of Week (0=Mon ... 6=Sun)")
plt.ylabel("Total Inside")
plt.show()
# ---------------------------------------------------model--------------------------------------------------------------
model = LinearRegression()
model.fit(X_train, Y_train)

# preds = []
# for i in range(len(X_test)):
#     pred = model.predict(X_test.iloc[i:i+1])[0]
#     preds.append(pred)

preds = model.predict(X_test)

# prediction
mae = mean_absolute_error(Y_test, preds)
rmse = np.sqrt(mean_squared_error(Y_test, preds))
r2 = r2_score(Y_test, preds)

print(f"MAE: {mae:.2f}")
print(f"RMSE: {rmse:.2f}")
print(f"R2: {r2:.2f}")


# model = RandomForestRegressor(n_estimators=200, random_state=42)
# model.fit(X_train, Y_train)
#
# preds = model.predict(X_test)
#
# # ارزیابی مدل
# mae = mean_absolute_error(Y_test, preds)
# rmse = np.sqrt(mean_squared_error(Y_test, preds))
# r2 = r2_score(Y_test, preds)
#
# print(f"MAE: {mae:.2f}")
# print(f"RMSE: {rmse:.2f}")
# print(f"R2: {r2:.2f}")


time_index = df.iloc[train_size:]['bucket_start']
plt.figure(figsize=(12,6))
plt.plot(time_index, Y_test.values, label='Actual')
plt.plot(time_index, preds, label='Predicted')
plt.xlabel('Time')
plt.ylabel('Total Inside (Next 15 min)')
plt.title('Actual vs Predicted Total Inside (Next 15 min)')
plt.legend()
plt.grid(True)
plt.show()

# save model
joblib.dump(model, '../../people_counting_model.joblib')
print("model saved successfully!")