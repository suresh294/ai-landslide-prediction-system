from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib

PROJECT_DIR = Path(__file__).resolve().parent
DATA_PATH = PROJECT_DIR / 'sensor_data.csv'
MODEL_PATH = PROJECT_DIR / 'landslide_model.pkl'

data = pd.read_csv(DATA_PATH)
required_columns = {'soil', 'tilt', 'risk'}
missing_columns = required_columns.difference(data.columns)
if missing_columns:
    raise ValueError(
        f"Dataset is missing required columns: {', '.join(sorted(missing_columns))}"
    )
if data.empty or data[list(required_columns)].isna().any().any():
    raise ValueError("Dataset must contain rows with no missing required values")

X = data[['soil', 'tilt']]
y = data['risk']

# Create Random Forest model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

# Train model
model.fit(X, y)

# Save trained model
joblib.dump(model, MODEL_PATH)

print("Model trained successfully!")