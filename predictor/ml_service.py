
from pathlib import Path
import joblib

# Path to the saved model directory
MODEL_DIR = Path(__file__).resolve().parent / "ml_models"

# Load the trained model pipeline
model = joblib.load(
    MODEL_DIR / "loan_logistic_pipeline.pkl"
)

# Load the predictor list
features = joblib.load(
    MODEL_DIR / "features.pkl"
)

# Load the classification threshold
threshold = joblib.load(
    MODEL_DIR / "threshold.pkl"
)
