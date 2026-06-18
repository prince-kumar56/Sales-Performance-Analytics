import pandas as pd
import sqlite3
import numpy as np

print("Loading raw data...")
df = pd.read_csv('01_Raw_Data/train.csv')

print("Data cleansing: Imputing missing postal code for Burlington, Vermont...")
# Impute ZIP 05401 for Burlington, Vermont
df.loc[(df['City'] == 'Burlington') & (df['State'] == 'Vermont') & (df['Postal Code'].isnull()), 'Postal Code'] = 5401.0

print("Data enrichment: Standardizing column names to snake_case...")
column_mapping = {
    'Row ID': 'row_id',
    'Order ID': 'order_id',
    'Order Date': 'order_date',
    'Ship Date': 'ship_date',
    'Ship Mode': 'ship_mode',
    'Customer ID': 'customer_id',
    'Customer Name': 'customer_name',
    'Segment': 'segment',
    'Country': 'country',
    'City': 'city',
    'State': 'state',
    'Postal Code': 'postal_code',
    'Region': 'region',
    'Product ID': 'product_id',
    'Category': 'category',
    'Sub-Category': 'sub_category',
    'Product Name': 'product_name',
    'Sales': 'sales'
}
df = df.rename(columns=column_mapping)

print("Data cleansing: Parsing dates to chronological ISO format (YYYY-MM-DD)...")
df['order_date'] = pd.to_datetime(df['order_date'], format='%d/%m/%Y').dt.strftime('%Y-%m-%d')
df['ship_date'] = pd.to_datetime(df['ship_date'], format='%d/%m/%Y').dt.strftime('%Y-%m-%d')

print("Data enrichment: Injecting synthetic metrics (quantity, discount, profit)...")
# Seed for reproducibility
np.random.seed(42)

# Quantity: 1 to 7 items per order item
df['quantity'] = (df['row_id'] % 7) + 1

# Discount mapping based on row index and category (reproducible)
def get_discount(row):
    cat = row['category']
    rid = row['row_id']
    if cat == 'Furniture':
        return 0.15 if rid % 2 == 0 else 0.0
    elif cat == 'Technology':
        return 0.20 if rid % 5 == 0 else 0.0
    else:  # Office Supplies
        return 0.10 if rid % 3 == 0 else 0.0

df['discount'] = df.apply(get_discount, axis=1)

# Profit margins based on standard Superstore distributions
margin_mapping = {
    'Tables': -0.15,
    'Bookcases': 0.05,
    'Chairs': 0.08,
    'Furnishings': 0.12,
    'Appliances': 0.20,
    'Art': 0.25,
    'Binders': 0.30,
    'Envelopes': 0.35,
    'Fasteners': 0.30,
    'Labels': 0.32,
    'Paper': 0.35,
    'Storage': 0.15,
    'Supplies': 0.10,
    'Accessories': 0.22,
    'Copiers': 0.40,
    'Machines': 0.05,
    'Phones': 0.18
}

df['profit_margin'] = df['sub_category'].map(margin_mapping).fillna(0.15)
df['profit'] = df['sales'] * df['profit_margin']

# Ensure postal code is stored as string and padded with leading zero
df['postal_code'] = df['postal_code'].astype(int).astype(str).str.zfill(5)

print("Creating SQL Database...")
conn = sqlite3.connect('02_SQL_Queries/superstore.db')
df.to_sql('superstore', conn, if_exists='replace', index=False)
conn.close()

print("Database ready! Columns converted to snake_case, dates parsed to YYYY-MM-DD, and profit/quantity/discount metrics injected successfully.")