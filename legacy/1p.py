import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# 1. Загрузить данные
df = pd.read_csv("winequality-red.csv")

# 2. Структура
print(df.shape)
print(df.dtypes)
print(df.isnull().sum())
print(df.duplicated().sum())

# 3. Визуализация
df.boxplot(figsize=(12, 6))
plt.show()

df.hist(figsize=(12, 10))
plt.show()

# 4. Корреляция
sns.heatmap(df.corr(), annot=True)
plt.show()

# 5. Зависимости
plt.scatter(df["alcohol"], df["quality"])
plt.xlabel("Alcohol")
plt.ylabel("Quality")
plt.show()

plt.scatter(df["volatile acidity"], df["quality"])
plt.xlabel("Volatile Acidity")
plt.ylabel("Quality")
plt.show()
