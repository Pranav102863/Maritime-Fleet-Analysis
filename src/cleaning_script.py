import os
import pandas as pd
import numpy as np
from math import radians, cos, sin, asin, sqrt

def haversine(lon1, lat1, lon2, lat2):
    """
    Calculates the great circle distance between two points 
    on the earth (specified in decimal degrees)
    """
    # Clean up any NaN values before math
    if any(pd.isna([lon1, lat1, lon2, lat2])):
        return 0
    
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
    dlon = lon2 - lon1 
    dlat = lat2 - lat1 
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a)) 
    r = 6371 # Radius of earth in kilometers
    return c * r

def process_maritime_data():
    # 1. Setup paths (Docker-friendly)
    input_path = os.getenv('INPUT_PATH', './data/ais_data.csv')
    output_path = os.getenv('OUTPUT_PATH', './data/cleaned_ais_data.csv')

    print(f"Reading data from {input_path}...")
    if not os.path.exists(input_path):
        print(f"Error: {input_path} not found.")
        return

    df = pd.read_csv(input_path)

    # 2. Cleanup & Type Conversion
    # Renaming mmsi to vessel_id for clarity
    df = df.rename(columns={'mmsi': 'vessel_id'})
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Fill missing values for physical dimensions
    df['draught'] = df['draught'].fillna(df['draught'].median())
    df['length'] = df['length'].fillna(df['length'].median())
    
    # 3. Calculate Distance Traveled
    # Sort to ensure distance is calculated chronologically per ship
    df = df.sort_values(by=['vessel_id', 'timestamp'])
    
    print("Calculating distances and fuel metrics...")
    df['prev_lat'] = df.groupby('vessel_id')['lat'].shift(1)
    df['prev_lon'] = df.groupby('vessel_id')['lon'].shift(1)

    df['distance_km'] = df.apply(
        lambda row: haversine(row['lon'], row['lat'], row['prev_lon'], row['prev_lat']), 
        axis=1
    )

    # 4. Maritime Performance Modeling
    # Fuel Consumption (Cubic Law): Speed^3 proportional to Fuel
    # We use 'sog' (Speed Over Ground)
    df['est_fuel_consumption'] = (df['sog']**3 * df['draught'] * df['length']) / 15000
    
    # Avoid division by zero for efficiency
    df['fuel_efficiency'] = np.where(
        df['est_fuel_consumption'] > 0.1,
        df['distance_km'] / df['est_fuel_consumption'],
        0
    )

    # 5. Filter Outliers (Ships at port or invalid speeds)
    # sog > 0.5 knots ensures we only analyze ships in transit
    df_cleaned = df[df['sog'] > 0.5].copy()

    # 6. Save Results
    print(f"Saving cleaned results to {output_path}...")
    df_cleaned.to_csv(output_path, index=False)
    print("Success! Data is ready for Power BI.")

if __name__ == "__main__":
    process_maritime_data()