# Industrial Digital Twin - Predictive Maintenance

A digital twin solution for industrial equipment that enables predictive maintenance using machine learning. This project simulates sensor data from industrial machines, trains a predictive model to detect potential failures, and provides a real-time dashboard for monitoring.

## Features

- **Real-time Sensor Data Simulation**: Simulates data from industrial sensors (temperature, vibration, current, etc.)
- **Predictive Maintenance**: Machine learning model predicts potential equipment failures
- **Interactive Dashboard**: Real-time visualization of sensor data and predictions
- **Alert System**: Notifications for abnormal conditions and potential failures
- **Historical Data Analysis**: Track sensor data over time to identify patterns

## Prerequisites

- Python 3.8+
- Node.js 14+ (for development)
- pip (Python package manager)

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/industrial-digital-twin.git
   cd industrial-digital-twin
   ```

2. Create and activate a virtual environment (recommended):
   ```bash
   # On Windows
   python -m venv venv
   .\venv\Scripts\activate
   
   # On macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Generate Sample Data** (if needed):
   ```bash
   python data_simulator.py
   ```
   This will create a `machine_data.csv` file with sample sensor data.

2. **Train the Predictive Model**:
   ```bash
   python train_model.py
   ```
   This will train the model and save it to `models/predictive_maintenance_model.joblib`.

3. **Run the Web Application**:
   ```bash
   python app.py
   ```
   The dashboard will be available at `http://localhost:5000`

## Project Structure

```
industrial-digital-twin/
├── app.py                # Flask web application
├── data_simulator.py     # Sensor data simulation
├── train_model.py        # Machine learning model training
├── requirements.txt      # Python dependencies
├── README.md             # This file
├── static/               # Static files (CSS, JS, images)
│   └── js/
│       └── dashboard.js  # Dashboard JavaScript
├── templates/            # HTML templates
│   └── index.html        # Main dashboard page
└── models/               # Trained models
```

## Machine Learning Model

The predictive maintenance model is based on a Random Forest Classifier that predicts the probability of equipment failure based on sensor readings. The model is trained on simulated data that includes normal operation and failure scenarios.

### Features Used for Prediction:
- Temperature (°C)
- Vibration (mm/s²)
- Current (A)
- Pressure (psi)
- RPM
- State Duration (minutes in current state)

## Dashboard Features

- **Real-time Monitoring**: Live updates of sensor readings
- **Interactive Charts**: Zoom and hover for detailed information
- **Alert System**: Visual and audio alerts for abnormal conditions
- **Responsive Design**: Works on desktop and tablet devices

## Extending the Project

### Adding Real Sensors
To connect real sensors:
1. Modify `data_simulator.py` to read from your sensor hardware
2. Update the data collection interval as needed
3. Ensure the data format matches what the model expects

### Customizing the Model
1. Edit `train_model.py` to use different algorithms or parameters
2. Add more features to the training data
3. Implement cross-validation and hyperparameter tuning

### Enhancing the Dashboard
1. Add more visualization types
2. Implement user authentication
3. Add data export functionality

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Inspired by Industry 4.0 and Industrial IoT applications
- Uses Plotly for interactive visualizations
- Built with Flask for the backend
