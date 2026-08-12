import pandas as pd
import os
from typing import Tuple

class PledgePolicyService:
    def __init__(self, excel_path: str = "data/pledge_policy.xlsx"):
        self.excel_path = excel_path
        self.load_policy()

    def load_policy(self):
        if os.path.exists(self.excel_path):
            try:
                self.df_cars = pd.read_excel(self.excel_path, sheet_name="Cars")
                self.df_cities = pd.read_excel(self.excel_path, sheet_name="Cities")
                return
            except Exception as e:
                print(f"Ошибка чтения Excel: {e}")
        
        # Резервные дефолтные правила
        self.df_cars = pd.DataFrame([
            {"mark": "Toyota", "model": "Camry", "min_year": 2005},
            {"mark": "Hyundai", "model": "Accent", "min_year": 2010},
            {"mark": "Kia", "model": "Rio", "min_year": 2010}
        ])
        self.df_cities = pd.DataFrame([{"city": "Алматы"}, {"city": "Астана"}, {"city": "Шымкент"}])

    def check_car(self, city: str, mark: str, model: str, year: int, steering: str) -> Tuple[bool, str]:
        allowed_cities = [c.lower() for c in self.df_cities['city'].tolist()]
        if city.lower() not in allowed_cities:
            return False, "Регион не входит в залоговую политику"

        if "прав" in steering.lower() or "right" in steering.lower():
            return False, "Праворульные авто не принимаются"

        match = self.df_cars[
            (self.df_cars['mark'].str.lower() == mark.lower()) & 
            (self.df_cars['model'].str.lower() == model.lower())
        ]

        if match.empty:
            return False, "Марка или модель отсутствует в залоговой политике"

        min_year = match.iloc[0]['min_year']
        if year < min_year:
            return False, f"Год выпуска ниже допустимого ({min_year})"

        return True, "Успешно"
