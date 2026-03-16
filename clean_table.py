import pandas as pd
from sqlalchemy import create_engine

DB_USER = "postgres"
DB_PASS = "Labali20_04"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "unicef_monitoring"

engine = create_engine(
    f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# Read the table back from PostgreSQL into a dataframe
print("Loading table from PostgreSQL...")
df = pd.read_sql("SELECT * FROM media_monitoring", engine)

print(f"Shape before cleaning: {df.shape}")

# Drop all columns that pandas named 'unnamed_x' 
# — these are empty Excel columns with no header
unnamed_cols = [col for col in df.columns if col.startswith('unnamed')]
df.drop(columns=unnamed_cols, inplace=True)
print(f"Dropped {len(unnamed_cols)} unnamed columns")

# Drop any remaining columns that are more than 80% empty
# — no point storing columns that are mostly null
before = df.shape[1]
df.dropna(axis=1, thresh=int(len(df) * 0.2), inplace=True)
after = df.shape[1]
print(f"Dropped {before - after} mostly-empty columns")

print(f"Shape after cleaning: {df.shape}")
print(f"Final columns: {list(df.columns)}")

# Write the clean version back to PostgreSQL, replacing the messy original
df.to_sql(
    name='media_monitoring',
    con=engine,
    if_exists='replace',
    index=False,
    chunksize=500
)

# Also update the CSV in your project folder
df.to_csv(r"D:\DataAnalysisProject\media_monitoring_clean.csv", index=False)

print("\nDone! Clean table saved to PostgreSQL and CSV.")