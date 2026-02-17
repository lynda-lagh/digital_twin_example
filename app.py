from flask import Flask, request, jsonify, render_template, send_from_directory, send_file
from flask_cors import CORS
import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import joblib
from data_simulator import MachineDataSimulator
from pathlib import Path

# Initialize Flask app
app = Flask(__name__, 
            static_folder='static',
            template_folder='templates',
            static_url_path='')

# Ensure static directory exists
static_path = Path('static')
static_path.mkdir(exist_ok=True)
(static_path / 'js').mkdir(exist_ok=True)
(static_path / 'img').mkdir(exist_ok=True)
CORS(app)

# Global variables
simulator = MachineDataSimulator()
model = None

# Load the trained model
def load_model():
    global model
    try:
        model = joblib.load('models/predictive_maintenance_model.joblib')
        print("Model loaded successfully")
    except Exception as e:
        print(f"Error loading model: {e}")
        model = None

# Load model when the app starts
load_model()

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/sensor-data', methods=['GET'])
def get_sensor_data():
    """Get the latest sensor data from the simulator."""
    data = simulator.generate_reading()
    return jsonify(data)

@app.route('/api/predict', methods=['POST'])
def predict():
    """Make a prediction using the trained model."""
    if model is None:
        return jsonify({
            'error': 'Model not loaded',
            'probability': None
        }), 500
    
    try:
        # Get data from request
        data = request.get_json()
        
        # Prepare features for prediction
        features = [
            'temperature', 'vibration', 'current', 
            'pressure', 'rpm', 'state_duration'
        ]
        
        # Create feature vector
        X = pd.DataFrame([{
            f: float(data.get(f, 0)) for f in features
        }])
        
        # Make prediction
        failure_prob = model.predict_proba(X)[0][1]
        
        return jsonify({
            'probability': float(failure_prob),
            'status': 'warning' if failure_prob > 0.5 else 'normal',
            'features': data
        })
    except Exception as e:
        return jsonify({
            'error': str(e),
            'probability': None
        }), 400

@app.route('/api/historical-data')
def get_historical_data():
    """Get historical data for visualization."""
    try:
        # Try to load existing data or generate sample data
        try:
            df = pd.read_csv('machine_data.csv')
        except FileNotFoundError:
            # Generate sample data if none exists
            df = pd.DataFrame([simulator.generate_reading() for _ in range(100)])
        
        # Convert to list of dicts for JSON serialization
        data = df.to_dict('records')
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Serve static files
@app.route('/static/<path:path>')
def serve_static(path):
    return send_from_directory('static', path)

@app.route('/favicon.ico')
def favicon():
    return send_from_directory(os.path.join(app.root_path, 'static'),
                             'favicon.ico', mimetype='image/vnd.microsoft.icon')

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('static', exist_ok=True)
    os.makedirs('templates', exist_ok=True)
    os.makedirs('models', exist_ok=True)
    
    # Run the app
    app.run(debug=True, port=5000)
