import numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from typing import Dict, Any

# Synthetic Training Data for ML Ensemble Classifier (Sentiment & Intent Classification)
TRAINING_TEXTS = [
    "This AI agent is awesome and works incredibly well",
    "Great performance fast response high quality code",
    "Excellent tool integration smooth interface amazing",
    "Loved the multi theme UI and fast tool execution",
    "Super clean execution beautiful design outstanding",
    
    "Terrible crash broken error bad output horrible",
    "Failed to execute invalid parameters worst code ever",
    "Disappointed slow response buggy error failed tool",
    "Waste of time completely broken defective junk",
    "Useless bad performance total failure defect",

    "Calculate math expression solve equation square root",
    "What is the weather forecast temperature in city",
    "Convert currency live exchange rate usd to inr",
    "Check github repository stars and forks count",
    "Summarize wikipedia page article topic summary"
]

TRAINING_LABELS = [
    "Positive", "Positive", "Positive", "Positive", "Positive",
    "Negative", "Negative", "Negative", "Negative", "Negative",
    "Neutral/Query", "Neutral/Query", "Neutral/Query", "Neutral/Query", "Neutral/Query"
]


class MLEnsemblePipeline:
    def __init__(self):
        self.vectorizer = CountVectorizer()
        X = self.vectorizer.fit_transform(TRAINING_TEXTS)
        y = TRAINING_LABELS

        # 1. Random Forest Classifier
        self.rf_model = RandomForestClassifier(n_estimators=15, random_state=42)
        self.rf_model.fit(X, y)

        # 2. Multinomial Naive Bayes Classifier
        self.nb_model = MultinomialNB()
        self.nb_model.fit(X, y)

        # 3. Logistic Regression Classifier
        self.lr_model = LogisticRegression(random_state=42)
        self.lr_model.fit(X, y)

        # 4. Soft Voting Ensemble Classifier
        self.ensemble_model = VotingClassifier(
            estimators=[
                ('random_forest', self.rf_model),
                ('naive_bayes', self.nb_model),
                ('logistic_regression', self.lr_model)
            ],
            voting='soft'
        )
        self.ensemble_model.fit(X, y)

    def predict(self, input_text: str) -> Dict[str, Any]:
        if not input_text or not input_text.strip():
            return {"error": "Input text cannot be empty."}

        X_input = self.vectorizer.transform([input_text.strip()])

        # Predictions from individual estimators
        rf_pred = self.rf_model.predict(X_input)[0]
        nb_pred = self.nb_model.predict(X_input)[0]
        lr_pred = self.lr_model.predict(X_input)[0]

        # Ensemble prediction & probabilities
        ensemble_pred = self.ensemble_model.predict(X_input)[0]
        probs = self.ensemble_model.predict_proba(X_input)[0]
        classes = self.ensemble_model.classes_

        prob_dict = {cls: round(float(prob) * 100, 1) for cls, prob in zip(classes, probs)}

        # Voting consensus count
        votes = [rf_pred, nb_pred, lr_pred]
        consensus_ratio = f"{votes.count(ensemble_pred)}/3"

        return {
            "input_text": input_text,
            "ensemble_prediction": ensemble_pred,
            "confidence": f"{max(prob_dict.values())}%",
            "voting_consensus": consensus_ratio,
            "individual_model_predictions": {
                "Random_Forest": rf_pred,
                "Naive_Bayes": nb_pred,
                "Logistic_Regression": lr_pred
            },
            "class_probabilities": prob_dict,
            "formatted": f"🤖 ML Ensemble Prediction: {ensemble_pred.upper()} (Confidence: {max(prob_dict.values())}%, Voting Consensus: {consensus_ratio})\n"
                        f"• Random Forest: {rf_pred}\n• Naive Bayes: {nb_pred}\n• Logistic Regression: {lr_pred}"
        }


# Global ML Ensemble Instance
_ML_ENSEMBLE = MLEnsemblePipeline()


def ml_ensemble_predict(text_or_features: str) -> Dict[str, Any]:
    """
    ML Ensemble Classifier Tool.
    Uses an ensemble voting classifier combining Random Forest, Multinomial Naive Bayes,
    and Logistic Regression models trained on scikit-learn.
    Returns individual model votes, ensemble consensus, and probability confidence.
    """
    if not text_or_features or not isinstance(text_or_features, str):
        return {"error": "Input text_or_features must be a non-empty string."}

    return _ML_ENSEMBLE.predict(text_or_features)
