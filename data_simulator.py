import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random

class MachineDataSimulator:
    def __init__(self, machine_id='M001', failure_rate=0.001):
        """
        Initialize the machine data simulator.
        
        Args:
            machine_id (str): Unique identifier for the machine
            failure_rate (float): Probability of failure in each time step (0-1)
        """
        self.machine_id = machine_id
        self.failure_rate = failure_rate
        self.time = datetime.now()
        self.state = 'normal'  # normal, warning, failure
        self.state_duration = 0
        
        # Normal operating parameters (mean, std)
        self.params = {
            'temperature': (75.0, 5.0),    # °C
            'vibration': (2.5, 0.5),       # mm/s²
            'current': (15.0, 1.0),        # Amps
            'pressure': (100.0, 10.0),     # psi
            'rpm': (1750.0, 50.0)          # Rotations per minute
        }
        
    def _calculate_derived_features(self, readings):
        """Calculate derived features for the model."""
        # Add derived features
        readings['temp_vibration_ratio'] = readings['temperature'] / (readings['vibration'] + 1e-6)
        readings['current_rpm_ratio'] = readings['current'] / (readings['rpm'] + 1e-6)
        readings['pressure_temp_ratio'] = readings['pressure'] / (readings['temperature'] + 1e-6)
        
        # Initialize trend features (will be updated with rolling window later)
        readings.update({
            'temperature_trend': 0.0,
            'vibration_trend': 0.0,
            'current_trend': 0.0
        })
        
        return readings
        
    def generate_reading(self):
        """Generate a single reading with current sensor values."""
        self.time = datetime.now()
        
        # Generate readings based on current state
        if self.state == 'normal':
            readings = self._generate_normal_readings()
            self.state_duration += 1
            
            # Random chance of entering warning state
            if random.random() < self.failure_rate:
                self.state = 'warning'
                self.state_duration = 0
                
        elif self.state == 'warning':
            readings = self._generate_warning_readings()
            self.state_duration += 1
            
            # After some time in warning, either fail or recover
            if self.state_duration > 10:  # Stay in warning for at least 10 readings
                if random.random() < 0.7:  # 70% chance to fail
                    self.state = 'failure'
                    self.state_duration = 0
                else:  # 30% chance to recover
                    self.state = 'normal'
                    self.state_duration = 0
                    
        else:  # failure state
            readings = self._generate_failure_readings()
            self.state_duration += 1
            
            # After some time in failure, recover to normal
            if self.state_duration > 20:  # Stay in failure for at least 20 readings
                self.state = 'normal'
                self.state_duration = 0
        
        # Add derived features
        readings = self._calculate_derived_features(readings)
        
        # Add metadata
        readings.update({
            'timestamp': self.time.isoformat(),
            'machine_id': self.machine_id,
            'state': self.state,
            'state_duration': self.state_duration,
            'failure': 1 if self.state == 'failure' else 0
        })
        
        return readings
    
    def _generate_normal_readings(self):
        """Generate sensor readings for normal operation."""
        readings = {}
        for param, (mean, std) in self.params.items():
            readings[param] = np.random.normal(mean, std)
            
            # Ensure readings stay within physical limits
            if param == 'temperature':
                readings[param] = max(20, min(120, readings[param]))
            elif param == 'vibration':
                readings[param] = max(0.1, min(10.0, readings[param]))
            elif param == 'current':
                readings[param] = max(0, min(30.0, readings[param]))
            elif param == 'pressure':
                readings[param] = max(50, min(150, readings[param]))
            elif param == 'rpm':
                readings[param] = max(1000, min(2000, readings[param]))
                
        return readings
    
    def _generate_warning_readings(self):
        """Generate sensor readings indicating a warning."""
        # Start with normal readings
        readings = self._generate_normal_readings()
        
        # Simulate increasing temperature and vibration during warning
        temp_increase = 0.05 * self.state_duration
        vib_increase = 0.1 * self.state_duration
        
        readings['temperature'] = min(
            readings['temperature'] * (1.0 + temp_increase),
            readings['temperature'] * 1.2  # Cap at 20% increase
        )
        
        readings['vibration'] = min(
            readings['vibration'] * (1.0 + vib_increase),
            readings['vibration'] * 2.0  # Cap at 2x increase
        )
        
        return readings
    
    def _generate_failure_readings(self):
        """Generate sensor readings indicating a failure."""
        # Start with normal readings
        readings = self._generate_normal_readings()
        
        # More pronounced failure patterns
        failure_severity = min(1.0, 0.1 + (self.state_duration * 0.05))  # Cap at 1.0
        
        # Simulate increasing temperature and vibration during failure
        temp_increase = 0.1 * self.state_duration
        vib_increase = 0.15 * self.state_duration
        current_increase = 0.05 * self.state_duration
        
        readings['temperature'] = min(
            readings['temperature'] * (1.0 + temp_increase),
            readings['temperature'] * 1.5  # Cap at 50% increase
        )
        
        readings['vibration'] = min(
            readings['vibration'] * (1.0 + vib_increase),
            readings['vibration'] * 3.0  # Cap at 3x increase
        )
        
        readings['current'] = min(
            readings['current'] * (1.0 + current_increase),
            readings['current'] * 1.3  # Cap at 30% increase
        )
        
        # More significant and realistic failure patterns
        if random.random() > 0.5:  # 50% chance of pressure issues
            readings['pressure'] *= random.uniform(0.7, 1.3)  # More variation
            
        if random.random() > 0.5:  # 50% chance of RPM issues
            rpm_variation = random.uniform(0.8, 1.2)
            readings['rpm'] = min(max(
                readings['rpm'] * rpm_variation,
                readings['rpm'] * 0.7  # Min 70% of normal
            ), readings['rpm'] * 1.3)  # Max 130% of normal
            
        return readings

def calculate_trends(df, window=5):
    """Calculate rolling trends for the time series data."""
    # Sort by machine and timestamp
    df = df.sort_values(['machine_id', 'timestamp'])
    
    # Calculate rolling means for trend features
    for col in ['temperature', 'vibration', 'current']:
        # Calculate rolling mean
        rolling_mean = df.groupby('machine_id')[col].rolling(
            window=window, min_periods=2
        ).mean().reset_index(level=0, drop=True)
        
        # Calculate percentage change from previous value
        trend = rolling_mean.pct_change()
        
        # Fill first value with 0
        trend = trend.fillna(0)
        
        # Update the trend column
        df[f'{col}_trend'] = trend
    
    return df

def generate_historical_data(days=30, machines=3):
    """
    Generate historical data for multiple machines.
    
    Args:
        days (int): Number of days of historical data to generate
        machines (int): Number of machines to generate data for
    """
    data = []
    end_time = datetime.now()
    start_time = end_time - timedelta(days=days)
    
    print(f"Generating historical data for {machines} machines over {days} days...")
    
    # Create a simulator for each machine
    simulators = [MachineDataSimulator(machine_id=f"M{i:03d}") for i in range(1, machines + 1)]
    
    # Generate data at 5-minute intervals
    current_time = start_time
    while current_time < end_time:
        for simulator in simulators:
            # Generate a reading for each machine
            reading = simulator.generate_reading()
            reading['timestamp'] = current_time.isoformat()
            data.append(reading)
        
        # Move to next 5-minute interval
        current_time += timedelta(minutes=5)
    
    # Convert to DataFrame
    df = pd.DataFrame(data)
    
    # Calculate trends
    df = calculate_trends(df)
    
    # Save to CSV
    df.to_csv('machine_data.csv', index=False)
    print(f"Generated {len(df)} data points saved to 'machine_data.csv'")
    
    # Print some statistics
    print("\nData Statistics:")
    print(f"Total records: {len(df)}")
    print(f"Failure rate: {df['failure'].mean():.2%}")
    print("\nFirst few records:")
    print(df.head())

if __name__ == "__main__":
    # Generate and save sample data
    generate_historical_data(days=30, machines=3)
