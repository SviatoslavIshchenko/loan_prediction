
import joblib
import pandas as pd
from pathlib import Path

# Path to the saved model
BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "predictor" / "ml_models"

# Load the pipeline
model = joblib.load(MODEL_DIR / "loan_logistic_pipeline.pkl")

# Get pipeline steps
preprocessor = model.named_steps["preprocessor"]
classifier = model.named_steps["classifier"]

# Feature names after preprocessing
feature_names = preprocessor.get_feature_names_out()

# Logistic regression coefficients
coefficients = classifier.coef_[0]

# Build the table
importance = pd.DataFrame({
    "Feature": feature_names,
    "Coefficient": coefficients,
    "Absolute Coefficient": abs(coefficients)
})

# Sort by coefficient magnitude
importance = importance.sort_values(
    by="Absolute Coefficient",
    ascending=False
)

print("\nLogistic Regression coefficients:")
print(importance.to_string(index=False))
