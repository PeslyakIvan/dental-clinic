import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# 1. Загрузить данные
df = pd.read_csv("winequality-red.csv")

# 2. Структура
print("Размер датасета:", df.shape)
print("\nТипы данных:\n", df.dtypes)
print("\nПропуски по столбцам:\n", df.isnull().sum())
print("\nКоличество дубликатов:", df.duplicated().sum())

# 3. Визуализация

# 3.1 Boxplot — по сетке отдельных subplot'ов (без схлопывания шкал)
df.plot(
    kind="box",
    subplots=True,
    layout=(3, 4),
    figsize=(14, 10),
    sharex=False,
    sharey=False,
)
plt.tight_layout()
plt.savefig("fig1_boxplot_grid.png", dpi=120)
plt.show()

# 3.2 Гистограммы распределений
df.hist(figsize=(12, 10), bins=20)
plt.tight_layout()
plt.savefig("fig2_histograms.png", dpi=120)
plt.show()

# 4. Корреляция
plt.figure(figsize=(11, 9))
sns.heatmap(df.corr(), annot=True, fmt=".2f", cmap="rocket_r")
plt.tight_layout()
plt.savefig("fig3_heatmap.png", dpi=120)
plt.show()

# 5. Зависимости

# 5.1 Alcohol vs Quality (из рекомендации по EDA)
plt.figure(figsize=(6, 5))
plt.scatter(df["alcohol"], df["quality"], alpha=0.4)
plt.xlabel("Alcohol")
plt.ylabel("Quality")
plt.title("Alcohol vs Quality")
plt.tight_layout()
plt.savefig("fig4_alcohol_quality.png", dpi=120)
plt.show()

# 5.2 Volatile acidity vs Quality (из рекомендации по EDA)
plt.figure(figsize=(6, 5))
plt.scatter(df["volatile acidity"], df["quality"], alpha=0.4)
plt.xlabel("Volatile Acidity")
plt.ylabel("Quality")
plt.title("Volatile Acidity vs Quality")
plt.tight_layout()
plt.savefig("fig5_volatile_quality.png", dpi=120)
plt.show()

# 5.3 Fixed acidity vs pH — неочевидная зависимость между двумя числовыми признаками
plt.figure(figsize=(6, 5))
plt.scatter(df["fixed acidity"], df["pH"], alpha=0.4, color="darkred")
plt.xlabel("Fixed Acidity")
plt.ylabel("pH")
plt.title("Fixed Acidity vs pH")
plt.tight_layout()
plt.savefig("fig6_fixedacidity_ph.png", dpi=120)
plt.show()
