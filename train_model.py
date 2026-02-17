import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix, roc_auc_score
from sklearn.utils.class_weight import compute_class_weight
import joblib
import os

class PredictiveMaintenanceModel:
    def __init__(self):
        self.model = None
        self.features = [
            'temperature', 'vibration', 'current', 
            'pressure', 'rpm', 'state_duration',
            'temp_vibration_ratio', 'current_rpm_ratio', 'pressure_temp_ratio',
            'temperature_trend', 'vibration_trend', 'current_trend'
        ]
        self.target = 'failure'
        
    def load_data(self, filepath):
        """Load and prepare the data."""
        print(f"Loading data from {filepath}...")
        df = pd.read_csv(filepath)
        
        # Ensure we have the required columns
        required_columns = self.features + [self.target]
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise ValueError(f"Missing required columns in data: {missing_columns}")
        
        # Feature engineering
        df['temp_vibration_ratio'] = df['temperature'] / (df['vibration'] + 1e-6)
        df['current_rpm_ratio'] = df['current'] / (df['rpm'] + 1e-6)
        df['pressure_temp_ratio'] = df['pressure'] / (df['temperature'] + 1e-6)
        
        # Rolling features for trend detection
        window = 5
        for col in ['temperature', 'vibration', 'current']:
            df[f'{col}_trend'] = df[col].rolling(window=window).mean() / df[col].shift(1).rolling(window=window).mean() - 1
        
        # Drop rows with NaN values from rolling features
        df = df.dropna()
        
        # Prepare features and target
        X = df[self.features]
        y = df[self.target]
        
        return X, y
    
    def train(self, X, y):
        """Train the model."""
        print("Training model...")
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Calculate class weights
        class_weights = compute_class_weight(
            'balanced',
            classes=np.unique(y_train),
            y=y_train
        )
        class_weight_dict = dict(zip(np.unique(y_train), class_weights))
        
        # Train Random Forest model with balanced class weights
        self.model = RandomForestClassifier(
            n_estimators=200,
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            class_weight=class_weight_dict,
            random_state=42,
            n_jobs=-1
        )
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluate on test set
        y_pred = self.model.predict(X_test_scaled)
        
        print("\nModel Evaluation:")
        print(f"Accuracy: {accuracy_score(y_test, y_pred):.4f}")
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred))
        
        return self.model
    
    def predict_failure_probability(self, X):
        """Predict the probability of failure."""
        if not hasattr(self, 'model'):
            raise RuntimeError("Model has not been trained yet.")
        
        # Ensure X has the right features
        if isinstance(X, dict):
            X = pd.DataFrame([X])
        
        # Get probability of failure (class 1)
        proba = self.model.predict_proba(X)
        return proba[0][1]  # Return probability of failure
    
    def save_model(self, filepath='model.joblib'):
        """Save the trained model to disk."""
        if not hasattr(self, 'model'):
            raise RuntimeError("Model has not been trained yet.")
            
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        # Save the model
        joblib.dump(self.model, filepath)
        print(f"Model saved to {filepath}")
    
    def load_model(self, filepath='model.joblib'):
        """Load a trained model from disk."""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Model file not found: {filepath}")
            
        self.model = joblib.load(filepath)
        print(f"Model loaded from {filepath}")
        return self

def main():
    # Initialize the model
    pm_model = PredictiveMaintenanceModel()
    
    try:
        # Try to load existing data
        X, y = pm_model.load_data('machine_data.csv')
    except FileNotFoundError:
        print("No existing data found. Please run data_simulator.py first.")
        return
    
    # Train the model
    pm_model.train(X, y)
    
    # Save the trained model
    pm_model.save_model('models/predictive_maintenance_model.joblib')
    
    # Example prediction with all required features
    example_reading = {
        'temperature': 82.5,
        'vibration': 3.2,
        'current': 16.8,
        'pressure': 95.0,
        'rpm': 1680.0,
        'state_duration': 10,
        'temp_vibration_ratio': 82.5 / 3.2,
        'current_rpm_ratio': 16.8 / 1680.0,
        'pressure_temp_ratio': 95.0 / 82.5,
        'temperature_trend': 0.05,
        'vibration_trend': 0.1,
        'current_trend': 0.02
    }
    
    # Filter only the features used in the model
    example_features = {k: example_reading[k] for k in pm_model.features}
    failure_prob = pm_model.predict_failure_probability(example_features)
    
    print(f"\nExample prediction for machine reading:")
    for k, v in example_reading.items():
        print(f"{k}: {v:.2f}")
    print(f"\nPredicted failure probability: {failure_prob*100:.2f}%")

if __name__ == "__main__":
    main()
