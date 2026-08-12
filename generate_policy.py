import pandas as pd

df_cars = pd.DataFrame([
    {"mark": "Toyota", "model": "Camry", "min_year": 2005},
    {"mark": "Toyota", "model": "Corolla", "min_year": 2005},
    {"mark": "Hyundai", "model": "Accent", "min_year": 2010},
    {"mark": "Hyundai", "model": "Elantra", "min_year": 2010},
    {"mark": "Kia", "model": "Rio", "min_year": 2010},
])

df_cities = pd.DataFrame([
    {"city": "Алматы"},
    {"city": "Астана"},
    {"city": "Шымкент"}
])

with pd.ExcelWriter("data/pledge_policy.xlsx", engine="openpyxl") as writer:
    df_cars.to_excel(writer, sheet_name="Cars", index=False)
    df_cities.to_excel(writer, sheet_name="Cities", index=False)

print("✅ Файл data/pledge_policy.xlsx сгенерирован!")
