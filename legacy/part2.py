import pandas as pd
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

# Загрузка данных
df = pd.read_csv("winequality-red.csv")

# Удаление дубликатов
df = df.drop_duplicates()

# Целевая переменная (мультиклассовая классификация, quality "как есть": 3-8)
y = df["quality"]

# Признаки
X = df[["volatile acidity", "citric acid", "chlorides", "alcohol"]]

# Разделение на train/test
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=42, stratify=y
)

# Масштабирование (fit только на train, чтобы избежать утечки данных)
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

# Модели
knn = KNeighborsClassifier(n_neighbors=5)
svc = SVC(kernel="rbf", gamma="scale")

# Обучение
knn.fit(X_train, y_train)
svc.fit(X_train, y_train)

# Предсказания
y_pred_knn = knn.predict(X_test)
y_pred_svc = svc.predict(X_test)

# Метрики
print("\n=== Результаты (мультиклассовая классификация) ===")
print("KNN:")
print("Accuracy:", round(accuracy_score(y_test, y_pred_knn), 4))
print(
    "F1-score (weighted):", round(f1_score(y_test, y_pred_knn, average="weighted"), 4)
)
print("F1-score (macro):", round(f1_score(y_test, y_pred_knn, average="macro"), 4))

print("\nSVC:")
print("Accuracy:", round(accuracy_score(y_test, y_pred_svc), 4))
print(
    "F1-score (weighted):", round(f1_score(y_test, y_pred_svc, average="weighted"), 4)
)
print("F1-score (macro):", round(f1_score(y_test, y_pred_svc, average="macro"), 4))
