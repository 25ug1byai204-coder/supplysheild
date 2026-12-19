
import pandas as pd
from pathlib import Path

folder = Path("data/original")

for file in folder.glob("*.csv"):

    print("\n" + "=" * 60)
    print("FILE:", file.name)
    print("=" * 60)

    try:
        df = pd.read_csv(file)

        print("\nTotal rows:", len(df))
        print("\nTotal columns:", len(df.columns))

        print("\nColumn names:")
        print(df.columns.tolist())

        print("\nFirst 5 records:")
        print(df.head())

        print("\nMissing values:")
        print(df.isnull().sum())

    except Exception as e:
        print("Error:", e)
