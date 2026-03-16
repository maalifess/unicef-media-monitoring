import pandas as pd
from sqlalchemy import create_engine
import os

PROJECT_DIR = r"D:\DataAnalysisProject"

DB_USER = "postgres"
DB_PASS = "Labali20_04"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "unicef_monitoring"

print("Loading Excel file...")
df = pd.read_excel(
    r'C:\Users\ADMIN\Downloads\HPV Monitoring data Sep25-Jan26.xlsx',
    sheet_name='Combined'
)

print(f"Loaded {len(df)} rows and {len(df.columns)} columns")
print(f"Columns: {list(df.columns)}")

df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(' ', '_')
    .str.replace(r'[^a-z0-9_]', '', regex=True)
)

print(f"Cleaned columns: {list(df.columns)}")

csv_path = os.path.join(PROJECT_DIR, "media_monitoring_clean.csv")
df.to_csv(csv_path, index=False)
print(f"Saved cleaned CSV to {csv_path}")

engine = create_engine(
    f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

print("Loading into PostgreSQL...")
df.to_sql(
    name='media_monitoring',
    con=engine,
    if_exists='replace',
    index=False,
    chunksize=500
)

print("Done! Table 'media_monitoring' created successfully.")