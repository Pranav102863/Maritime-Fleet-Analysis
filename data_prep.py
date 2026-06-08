import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

# 1. Get the absolute path to the folder where this script is saved
base_path = os.path.dirname(os.path.abspath(__file__))

# 2. Point to the file inside the 'data' folder
# This creates a path like: .../Maritime Fleet Analysis Project/data/ais_data.csv
file_path = os.path.join(base_path, 'data', 'ais_data.csv')

print(f"Targeting file at: {file_path}")

if not os.path.exists(file_path):
    print(f"Error: Could not find the file. Please ensure 'ais_data.csv' is inside the 'data' folder.")
else:
    # Load the data
    df = pd.read_csv(file_path)
    num_rows = len(df)

    print(f"Successfully loaded {num_rows} rows. Injecting data...")

    # 3. Generate Synthetic Timestamps
    start_date = datetime.now() - timedelta(days=10)
    df['timestamp'] = [start_date + timedelta(minutes=i) for i in range(num_rows)]

    # 4. Generate Synthetic GPS Coordinates
    df['lat'] = 51.0 + np.random.uniform(-1.0, 1.0, size=num_rows)
    df['lon'] = 2.0 + np.random.uniform(-1.0, 1.0, size=num_rows)

    # 5. Save it back to the exact same location
    df.to_csv(file_path, index=False)