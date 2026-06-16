import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import re
import os

# ====================== CHANGE THIS PATH ======================
# Put the correct path to your CSV file here
file_path = r'C:\Users\Ose\Desktop\intermediate bincom\fifa21_raw_data.csv'   # ←←← UPDATE THIS

# Check if file exists
if not os.path.exists(file_path):
    print(f"❌ File not found at: {file_path}")
    print("Please update the 'file_path' variable with the correct location of your CSV file.")
    exit()

# Load the dataset
df = pd.read_csv(file_path, low_memory=False)

print("✅ File loaded successfully!")
print("Original shape:", df.shape)

# ====================== TASK 1: Height & Weight ======================
def height_to_cm(height):
    if isinstance(height, str):
        match = re.match(r"(\d+)'(\d+)?\"", height.strip())
        if match:
            feet = int(match.group(1))
            inches = int(match.group(2)) if match.group(2) else 0
            return round(feet * 30.48 + inches * 2.54, 2)
    return np.nan

df['Height_cm'] = df['Height'].apply(height_to_cm)

def weight_to_kg(weight):
    if isinstance(weight, str):
        match = re.search(r'(\d+)lbs', weight)
        if match:
            lbs = int(match.group(1))
            return round(lbs * 0.453592, 2)
    return np.nan

df['Weight_kg'] = df['Weight'].apply(weight_to_kg)

# ====================== TASK 2: Remove newlines ======================
for col in df.select_dtypes(include=['object']).columns:
    df[col] = df[col].astype(str).str.replace(r'\n+', ' ', regex=True).str.strip()

# ====================== TASK 3: Players >10 years at club ======================
df['Joined'] = pd.to_datetime(df['Joined'], errors='coerce')
df['Years_at_Club'] = (pd.Timestamp('2021-01-01') - df['Joined']).dt.days / 365.25

long_term = df[df['Years_at_Club'] > 10][['LongName', 'Team & Contract', 'Years_at_Club']]\
            .sort_values('Years_at_Club', ascending=False)

print(f"\nPlayers at same club >10 years: {len(long_term)}")
print("\nTop 10 longest serving players:")
print(long_term.head(10))

# ====================== TASK 4: Money columns ======================
def parse_money(val):
    if isinstance(val, str):
        val = val.replace('€', '').strip()
        if val.endswith('M'):
            return float(val[:-1]) * 1_000_000
        elif val.endswith('K'):
            return float(val[:-1]) * 1_000
        try:
            return float(val)
        except:
            return np.nan
    return np.nan

df['Value_num'] = df['Value'].apply(parse_money)
df['Wage_num'] = df['Wage'].apply(parse_money)
df['Release_Clause_num'] = df['Release Clause'].apply(parse_money)

# ====================== TASK 5: Star ratings ======================
for col in ['W/F', 'SM', 'IR']:
    if col in df.columns:
        df[col] = df[col].astype(str).str.extract(r'(\d+)')[0].astype(float)

# ====================== TASK 6: Underpaid players ======================
df['Value_Wage_Ratio'] = df['Value_num'] / df['Wage_num'].replace(0, np.nan)

underpaid = df.nlargest(15, 'Value_Wage_Ratio')[[
    'LongName', 'Value_num', 'Wage_num', 'Value_Wage_Ratio', 'Team & Contract'
]]

print("\n=== Top 15 Highly Valuable but Underpaid Players ===")
print(underpaid.round(2))

# Save cleaned file
df.to_csv('fifa21_cleaned.csv', index=False)
print("\n✅ Cleaned dataset saved as 'fifa21_cleaned.csv' in current folder")

# Scatter Plot
plt.figure(figsize=(12, 8))
plt.scatter(df['Wage_num'], df['Value_num'], alpha=0.6, s=15)
plt.xscale('log')
plt.yscale('log')
plt.xlabel('Wage (€)')
plt.ylabel('Market Value (€)')
plt.title('FIFA 21: Player Value vs Wage')
plt.grid(True, alpha=0.3)
plt.savefig('value_vs_wage.png', dpi=300)
print("📊 Scatter plot saved as 'value_vs_wage.png'")