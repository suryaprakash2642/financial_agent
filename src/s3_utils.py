import json
import os
from io import StringIO

# Local output directory
OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def upload_json(bucket, key, data):
    """Save JSON locally instead of S3"""
    filename = os.path.basename(key)
    filepath = os.path.join(OUTPUT_DIR, filename)
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)
    print(f"[SAVED] {filepath}")

def upload_csv(bucket, key, df):
    """Save CSV locally instead of S3"""
    filename = os.path.basename(key)
    filepath = os.path.join(OUTPUT_DIR, filename)
    df.to_csv(filepath, index=False)
    print(f"[SAVED] {filepath}")
