# Imports the datasets
import numpy as np
import pandas as pd

timeseries = pd.read_csv('timeseries.csv', parse_dates=['timestamp'])
sleep = pd.read_csv('sleep.csv')
subjects = pd.read_csv('subjects.csv')

# making column names more usable
timeseries.columns = timeseries.columns.str.replace(' ', '')
sleep.columns = sleep.columns.str.replace(' ', '')

#################
# data preprocessing
#################

# new dataframe with columns we need
X_df = timeseries[["user_id", "timestamp", "InclinometerOff", "InclinometerStanding", "InclinometerSitting", "InclinometerLying", "VectorMagnitude", "HR", "Steps","rr_mean"]]
print(X_df.head())

# getting start minute
current_minute = X_df.iloc[0]["timestamp"].minute

# creating and formatting temporary storage for datapoints
minute_datapoints = []
minute_aggregated_data = pd.DataFrame(columns=["user_id", "timestamp", "avg_hr", "avg_vector_magnitude", "sum_steps",
                                               "inc_standing", "inc_sitting", "inc_lying","rr_mean", "age", "height", "weight"])

# getting intial other data
current_user_id = X_df.iloc[0]["user_id"]
current_timestamp = X_df.iloc[0]["timestamp"]

import math
from math import nan

# methods to sum and average values for each minute datapoint

def average_values(datapoints, position):
    total = 0
    length = 0
    for row in datapoints:
      if not(math.isnan(row[position])):
        total += row[position]
        length += 1

    if (length != 0):
      average = (total / length)
      return average
    else:
      return 0

def sum_values(datapoints, position):
    total = 0
    for row in datapoints:
        total += row[position]
    return total

# function to determine inclinometer value

def determineInclinometerValue(datapoints):
    standing = 0
    sitting = 0
    lying = 0
    total = 0

    for row in datapoints:
        if row.InclinometerStanding == 1:
          standing += 1
          total += 1
        elif row.InclinometerSitting == 1:
          sitting += 1
          total += 1
        elif row.InclinometerLying == 1:
          lying += 1
          total += 1

    if (total != 0):
      values = [(standing / total), (sitting / total), (lying / total)]
    else:
      values = [0,0,0]
    return values

# method to return subject characteristics from subject.csv file (subject_info dataframe)

def returnSubjectCharacteristics(subject_info, user_id):
  return [subject_info.at[user_id - 1, "Age"], subject_info.at[user_id - 1, "Height"], subject_info.at[user_id - 1, "Weight"]]

# building subject_info dataframe

subject_info = pd.DataFrame(columns=["user_id", "Age", "Height", "Weight"])
subject_info['user_id'] = subjects['user_id']
subject_info['Age'] = subjects['Age']
subject_info['Height'] = subjects['Height']
subject_info['Weight'] = subjects['Weight']

# getting missing user age data
total = 0
length = 0
for row in subject_info.itertuples():
  total += row[2]
  length += 1

average = round((total / length))

subject_info.at[17, "Age"] = average

print(subject_info)

import math
from math import nan

small_minutes = []
small_minute_counter = 0

# looping through list of clean second datapoints
for row in X_df.itertuples():
    if (row.timestamp.minute == current_minute):
        minute_datapoints.append(row)
    else:
        # new minute found, check how many datapoints we have for previous minute
        if minute_datapoints.__len__() < 40:
            # logging
            small_minutes.append(len(minute_datapoints))
            if len(minute_datapoints) >= 35:
              small_minute_counter += 1

            # clear minute datapoints, ignore this minute
            minute_datapoints.clear()
        else:
            # get average values for hr and vector magnitude
            avg_hr = average_values(minute_datapoints, 8)
            avg_vector_magnitude = average_values(minute_datapoints, 7)
            sum_steps = sum_values(minute_datapoints, 9)
            rr_mean = average_values(minute_datapoints, 10)
            minute_inclinometer_values = determineInclinometerValue(minute_datapoints)
            physical_characteristics = returnSubjectCharacteristics(subject_info, row.user_id)

            if (math.isnan(physical_characteristics[0])):
              print(physical_characteristics)

            new_row = pd.DataFrame({"user_id": [current_user_id], "timestamp": [current_timestamp],
                                    "inc_standing": [minute_inclinometer_values[0]], "inc_sitting": [minute_inclinometer_values[1]],
                                    "inc_lying": [minute_inclinometer_values[2]], "avg_vector_magnitude": [avg_vector_magnitude],
                                    "sum_steps": [sum_steps], "avg_hr": [avg_hr], "rr_mean": [rr_mean], "age": [physical_characteristics[0]],
                                    "height": [physical_characteristics[1]], "weight": [physical_characteristics[2]]})



            minute_aggregated_data = pd.concat([minute_aggregated_data, new_row], ignore_index=True)

        # updating current values
        current_user_id = row.user_id
        current_timestamp = row.timestamp
        current_minute = row.timestamp.minute

        # clear datapoints for next minute
        minute_datapoints.clear()

# printing output data
print(minute_aggregated_data)

# saving output data for easy use during development
minute_aggregated_data.to_csv("minute_aggregated_data.csv", header=True, index=False)

# logging
print(small_minute_counter)

# reintroducing saved output data from before
minute_aggregated_data = pd.read_csv("minute_aggregated_data.csv", parse_dates=["timestamp"])


####################
# Label generation #
####################

from datetime import datetime, timedelta

# formatting datetime data
starting_date = datetime.strptime('2000-01-01 00:00:00', "%Y-%m-%d %H:%M:%S")
for row in sleep.itertuples(index=False):
    temp = row.OnsetTime.split(":")
    hours = temp[0]
    minutes = temp[1]
    startOfSleeping = starting_date + timedelta(days=(row.OnsetDate-1), hours=int(hours), minutes=int(minutes))

    temp = row.OutBedTime.split(":")
    hours = temp[0]
    minutes = temp[1]

    endOfSleeping = starting_date + timedelta(days=(row.OutBedDate-1), hours=int(hours), minutes=int(minutes))

#Assign labels to each row of inputted dataframe
list_labels = []
list_timestamps = []
for row in minute_aggregated_data.itertuples(index=False):     #change cleaned_minutes -> timeseries for seconds
    if startOfSleeping <= row.timestamp <= endOfSleeping:
        list_labels.append("1")
        continue
    else:
        list_labels.append("0")

import math
from math import nan

label_dataframe = pd.DataFrame({"label": list_labels})
print(label_dataframe.head())

# label dataframe for later
y = label_dataframe
y['label'] = y['label'].astype(int)
print(y.dtypes)

for row in y.itertuples():
  if math.isnan(row.label):
    print("Error with labels")

# Change timestamp to hour and minute columns
new_X = pd.DataFrame(columns=["hour", "minute", "avg_hr", "avg_vector_magnitude", "sum_steps", "inc_standing", "inc_sitting", "inc_lying"])
new_X['hour'] = new_X['hour'].astype(int)
new_X['minute'] = new_X['minute'].astype(int)
new_X['sum_steps'] = new_X['sum_steps'].astype(int)
for row in minute_aggregated_data.itertuples():
  new_row = pd.DataFrame({"hour": [row.timestamp.hour], "minute": [row.timestamp.minute], "avg_vector_magnitude": [row.avg_vector_magnitude], "avg_hr": [row.avg_hr], "sum_steps": [row.sum_steps], "inc_standing": [row.inc_standing], "inc_sitting": [row.inc_sitting], "inc_lying": [row.inc_lying]})

  new_X = pd.concat([new_X, new_row], ignore_index=True)

X = new_X

from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(X, y, train_size=0.80, test_size=0.20, random_state=1, stratify=y)

from sklearn.neural_network import MLPClassifier
from sklearn.datasets import make_classification
from sklearn.metrics import ConfusionMatrixDisplay, confusion_matrix, precision_score, recall_score, f1_score, accuracy_score

def generate_depth_string(n_perceptrons, n_layers):
  output = []
  n = 0
  while n != n_layers:
    output.append(n_perceptrons)
    n += 1

  return output

print(generate_depth_string(10, 5))

# testing width and depth values
width = 5
depth = 1
widths = []
depths = []
accuracies = []

while depth <= 5:
  while width <= 300:
    clf = MLPClassifier(hidden_layer_sizes=(generate_depth_string(width, depth)), random_state=1, max_iter=150).fit(X_train, y_train)
    print(f"Depth: {depth} Width: {width}")
    y_pred = clf.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    widths.append(width)
    depths.append(depth)
    accuracies.append(accuracy)
    width += 5
  depth += 1
  width = 5


import matplotlib.pyplot as plt

fig = plt.figure()
ax = plt.axes(projection='3d')
ax.set_xlabel('Width')
ax.set_ylabel('Depth')
ax.set_zlabel('Accuracy')

ax.plot3D(widths, depths, accuracies, 'green')

plt.show()

plt.plot(widths, accuracies)
plt.xlabel('Width')
plt.ylabel('Accuracy')
plt.show()

plt.plot(depths, accuracies)
plt.xlabel('Depth')
plt.ylabel('Accuracy')
plt.show

print(depths)
print(widths)
print(accuracies)

with open("nums.txt", "w") as f:
   f.write(depths)
   f.write(widths)
   f.write(accuracies)