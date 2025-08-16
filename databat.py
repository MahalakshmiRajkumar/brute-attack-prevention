import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Set parameters
num_rows = 1000
failed_attempts_threshold = 5  # More than 5 failed attempts
time_between_attempts_threshold = 10  # 10 seconds or less between attempts for brute force detection
network_traffic_limit = 300  # Arbitrary network traffic threshold for brute force detection
max_retry_interval = 30  # Max time allowed between consecutive clicks to avoid false detection

# Generate synthetic data
data = []

for _ in range(num_rows):
    is_brute_force = random.random() < 0.3  # 30% chance of being a brute force attempt for variation

    if is_brute_force:
        # Generate brute force-like characteristics
        failed_attempts = random.randint(failed_attempts_threshold + 1, 10)
        time_between_attempts = random.randint(1, time_between_attempts_threshold)
        network_traffic = random.randint(network_traffic_limit + 1, 5000)
    else:
        # Generate normal or non-brute force characteristics
        failed_attempts = random.randint(0, 5)
        time_between_attempts = random.randint(11, 20)  # More than 10 seconds for non-brute force
        network_traffic = random.randint(200, 300)

    timestamp = datetime.now() - timedelta(seconds=random.randint(0, 86400))
    username = f'user{random.randint(1, 20)}'
    source_ip = f'192.168.1.{random.randint(1, 255)}'
    outcome = random.choice(['Success', 'Fail'])

    data.append({
        'Timestamp': timestamp,
        'Username': username,
        'Source IP': source_ip,
        'Outcome': outcome,
        'Failed Attempts': failed_attempts,
        'Network Traffic (bytes)': network_traffic,
        'Time Between Attempts': time_between_attempts
    })

# Create DataFrame
df = pd.DataFrame(data).sort_values(by='Timestamp').reset_index(drop=True)

# Define brute force based on the new 10-second threshold
df['BruteForce'] = np.where(
    (df['Failed Attempts'] > failed_attempts_threshold) & 
    (df['Time Between Attempts'] <= time_between_attempts_threshold) & 
    (df['Network Traffic (bytes)'] > network_traffic_limit), 1, 0
)

# Define blocked status based on failed attempts
df['Blocked Status'] = np.where(df['Failed Attempts'] > failed_attempts_threshold, 1, 0)
df['Outcome'] = df['Outcome'].map({'Success': 0, 'Fail': 1})

# Save the updated dataset
df.to_csv('processed_brute_force_attack_dataset.csv', index=False)
print("Dataset saved as 'processed_brute_force_attack_dataset.csv'")
