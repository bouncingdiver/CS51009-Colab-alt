import pandas as pd
import matplotlib.pyplot as plt

subjects = pd.read_csv('subjects.csv')

print(subjects.columns)

for line in subjects.itertuples():
    print(f"Gender: {line.Gender} Age: {line.Age} Height: {line.Height} Weight: {line.Weight}")

plt.bar(subjects.user_id, subjects.Weight)
plt.show()

plt.bar(subjects.user_id, subjects.Age)
plt.show()
