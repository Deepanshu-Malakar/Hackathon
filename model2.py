import pandas as pd
import numpy as np
import joblib

from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

from xgboost import XGBClassifier
from catboost import CatBoostClassifier




df = pd.read_csv("dataset/Maternal Health Risk Data Set.csv")

print("Dataset Loaded")
print(df.head())




# Remove unrealistic values
df = df[(df['HeartRate'] > 40) & (df['HeartRate'] < 180)]
df = df[(df['Age'] > 15) & (df['Age'] < 60)]
df = df[(df['BodyTemp'] > 95) & (df['BodyTemp'] < 105)]




df["PulsePressure"] = df["SystolicBP"] - df["DiastolicBP"]
df["MeanArterialPressure"] = (2 * df["DiastolicBP"] + df["SystolicBP"]) / 3
df["BS_per_Age"] = df["BS"] / df["Age"]




df["RiskLevel"] = df["RiskLevel"].map({
    "low risk": 0,
    "mid risk": 1,
    "high risk": 2
})


X = df.drop("RiskLevel", axis=1)
y = df["RiskLevel"]




X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    stratify=y,
    random_state=42
)




rf_model = RandomForestClassifier(
    n_estimators=500,
    max_depth=None,
    class_weight="balanced",
    random_state=42
)

xgb_model = XGBClassifier(
    n_estimators=500,
    learning_rate=0.05,
    max_depth=4,
    subsample=0.8,
    colsample_bytree=0.8,
    eval_metric='mlogloss',
    random_state=42
)

cat_model = CatBoostClassifier(
    iterations=1000,
    learning_rate=0.03,
    depth=4,
    loss_function='MultiClass',
    verbose=0,
    random_seed=42
)



ensemble_model = VotingClassifier(
    estimators=[
        ('rf', rf_model),
        ('xgb', xgb_model),
        ('cat', cat_model)
    ],
    voting='soft'   # important for probability-based voting
)



print("\nTraining Ensemble Model...")
ensemble_model.fit(X_train, y_train)




y_pred = ensemble_model.predict(X_test)

print("\nAccuracy:", accuracy_score(y_test, y_pred))
print("\nClassification Report:\n")
print(classification_report(y_test, y_pred))




joblib.dump(ensemble_model, "maternal_ensemble_model1.pkl")

print("\nModel Saved Successfully!")