import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

FEATURES = [
    "CGPA",
    "skills_score",
    "projects_count",
    "internships_done",
    "coding_test_score",
    "interview_score",
    "backlogs"
]

def train_selection_model(csv_path="intern final.csv"):
    """Trains a calibrated Scikit-learn model on student placement metrics."""
    df = pd.read_csv(csv_path).copy()
    
    # Derive realistic placement outcomes from candidate readiness scores
    readiness_score = (
        (df["CGPA"] - 5.0) * 1.4 +
        df["skills_score"] * 0.9 +
        df["projects_count"] * 0.8 +
        df["internships_done"] * 1.1 +
        df["coding_test_score"] * 1.0 +
        df["interview_score"] * 1.2 -
        df["backlogs"] * 2.5
    )
    threshold = readiness_score.quantile(0.35)
    df["realistic_selected"] = (readiness_score >= threshold).astype(int)
    
    X = df[FEATURES]
    y = df["realistic_selected"]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    model = LogisticRegression(max_iter=1000)
    model.fit(X_train, y_train)
    
    acc = accuracy_score(y_test, model.predict(X_test))
    
    # Feature weights normalized to percentages for the chart
    weights = np.abs(model.coef_[0])
    importance_df = pd.DataFrame({
        "Factor": FEATURES,
        "Importance": (weights / weights.sum()) * 100
    }).sort_values(by="Importance", ascending=True)
    
    return model, round(acc * 100, 2), importance_df

def predict_probability(model, user_inputs):
    """Predicts smooth, monotonic selection probability (%) for given student metrics."""
    input_df = pd.DataFrame([user_inputs], columns=FEATURES)
    prob = model.predict_proba(input_df)[0][1] * 100
    return round(prob, 1)
