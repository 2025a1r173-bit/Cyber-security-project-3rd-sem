import os, joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from sklearn.pipeline import make_pipeline

MODEL = "model.pkl"

def train(path="data/dataset.csv"):
    df = pd.read_csv(path).dropna()
    Xtr, Xte, ytr, yte = train_test_split(df.text, df.label, test_size=0.25, random_state=1, stratify=df.label)
    clf = make_pipeline(TfidfVectorizer(ngram_range=(1, 2), lowercase=True, min_df=1),
                        LogisticRegression(max_iter=1000))
    clf.fit(Xtr, ytr)
    print(classification_report(yte, clf.predict(Xte), digits=3))  # precision / recall / F1
    joblib.dump(clf, MODEL)

def predict(text):
    """Returns {label: probability}. Empty dict if model not trained yet."""
    if not os.path.exists(MODEL):
        return {}
    clf = joblib.load(MODEL)
    return dict(zip(clf.classes_, clf.predict_proba([text])[0]))

if __name__ == "__main__":
    train()
