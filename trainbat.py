import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.metrics import classification_report, confusion_matrix
import joblib

df = pd.read_csv('processed_brute_force_attack_dataset.csv')

failed_attempts_threshold = 5
time_between_attempts_threshold = 10  # Adjusted to 10 seconds
network_traffic_limit = 300

df['BruteForce'] = np.where(
    (df['Failed Attempts'] > failed_attempts_threshold) & 
    (df['Time Between Attempts'] <= time_between_attempts_threshold) & 
    (df['Network Traffic (bytes)'] > network_traffic_limit), 1, 0
)

df['Outcome'] = df['Outcome'].map({'Success': 0, 'Fail': 1})

X = df.drop(columns=['Timestamp', 'BruteForce', 'Username', 'Source IP'])
y = df['BruteForce']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

models = {
    'Decision Tree': DecisionTreeClassifier(random_state=42),
    'Random Forest': RandomForestClassifier(random_state=42),
    'Gradient Boosting': HistGradientBoostingClassifier(random_state=42)
}

for model_name, model in models.items():
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    
    print(f"Model: {model_name}")
    print(confusion_matrix(y_test, y_pred))
    print(classification_report(y_test, y_pred))
    
    joblib.dump(model, f'{model_name.replace(" ", "_").lower()}_model.joblib')
    print(f"{model_name} model saved as '{model_name.replace(' ', '_').lower()}_model.joblib'\n")
