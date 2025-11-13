import requests
import json
import time
import os
from typing import List, Dict, Optional
import pandas as pd
from dotenv import load_dotenv

load_dotenv()


class FDCApiCollector:      
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('USDA_API_KEY')
        if not self.api_key:
            raise ValueError("API key required. Set USDA_API_KEY in .env file or pass as argument.")
        
        self.base_url = "https://api.nal.usda.gov/fdc/v1"
        self.headers = {"X-Api-Key": self.api_key}
        
    def search_foods(self, query: str, page_size: int = 50, page_number: int = 1) -> Dict:
        url = f"{self.base_url}/foods/search"
        params = {
            "query": query,
            "pageSize": min(page_size, 200),
            "pageNumber": page_number,
            "dataType": ["Foundation", "SR Legacy"]  # Focus on comprehensive data
        }
        
        try:
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error searching for '{query}': {e}")
            return {}
    
    def get_food_details(self, fdc_id: int) -> Dict:
        url = f"{self.base_url}/food/{fdc_id}"
        
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching food {fdc_id}: {e}")
            return {}
    
    def extract_nutrition_data(self, food_data: Dict) -> Dict:
        if not food_data:
            return {}
        
        # Extract basic info
        result = {
            'fdc_id': food_data.get('fdcId'),
            'description': food_data.get('description', ''),
            'data_type': food_data.get('dataType', ''),
            'brand_owner': food_data.get('brandOwner', ''),
        }
        
        # Extract nutrients
        nutrients = food_data.get('foodNutrients', [])
        nutrient_map = {
            'Energy': 'calories',
            'Protein': 'protein_g',
            'Total lipid (fat)': 'fat_g',
            'Carbohydrate, by difference': 'carbs_g',
            'Fiber, total dietary': 'fiber_g',
            'Sugars, total including NLEA': 'sugar_g',
            'Sodium, Na': 'sodium_mg',
            'Calcium, Ca': 'calcium_mg',
            'Iron, Fe': 'iron_mg',
            'Vitamin C, total ascorbic acid': 'vitamin_c_mg'
        }
        
        for nutrient in nutrients:
            nutrient_name = nutrient.get('nutrient', {}).get('name', '')
            amount = nutrient.get('amount')
            
            if nutrient_name in nutrient_map and amount is not None:
                result[nutrient_map[nutrient_name]] = amount
        
        # Set defaults for missing nutrients
        for key in ['calories', 'protein_g', 'fat_g', 'carbs_g', 'fiber_g', 
                   'sugar_g', 'sodium_mg', 'calcium_mg', 'iron_mg', 'vitamin_c_mg']:
            if key not in result:
                result[key] = 0.0
        
        return result
    
    def collect_category_data(self, food_categories: List[str], items_per_category: int = 30) -> pd.DataFrame:
        all_data = []
        
        for category in food_categories:
            print(f"\nCollecting data for: {category}")
            category_data = []
            page = 1
            
            while len(category_data) < items_per_category:
                search_results = self.search_foods(category, page_size=50, page_number=page)
                foods = search_results.get('foods', [])
                
                if not foods:
                    break
                
                for food in foods:
                    if len(category_data) >= items_per_category:
                        break
                    
                    fdc_id = food.get('fdcId')
                    if not fdc_id:
                        continue
                    
                    # Get detailed food information
                    food_details = self.get_food_details(fdc_id)
                    nutrition_data = self.extract_nutrition_data(food_details)
                    
                    if nutrition_data:
                        nutrition_data['category'] = category
                        category_data.append(nutrition_data)
                        print(f"  Collected: {nutrition_data.get('description', 'Unknown')[:50]}")
                    
                    # Rate limiting
                    time.sleep(0.2)
                
                page += 1
                if page > 10:  # Safety limit
                    break
            
            all_data.extend(category_data)
            print(f"Total collected for {category}: {len(category_data)} items")
            time.sleep(1)  # Pause between categories
        
        df = pd.DataFrame(all_data)
        return df


def main():
    food_categories = [
        'chicken breast',
        'salmon',
        'beef',
        'eggs',
        'milk',
        'cheese',
        'yogurt',
        'apple',
        'banana',
        'broccoli',
        'spinach',
        'carrot',
        'rice',
        'pasta',
        'bread',
        'oatmeal',
        'almonds',
        'peanut butter',
        'avocado',
        'olive oil',
        'turkey',
        'tofu',
        'quinoa',
        'sweet potato'
    ]
    
    collector = FDCApiCollector()
    
    print("Starting data collection from USDA FoodData Central API...")
    df = collector.collect_category_data(food_categories, items_per_category=12)
    
    from pathlib import Path
    project_root = Path(__file__).parent.parent
    output_path = project_root / 'data' / 'raw' / 'usda_nutrition_data.csv'
    df.to_csv(output_path, index=False)
    print(f"\nData collection complete!")
    print(f"Total items collected: {len(df)}")
    print(f"Data saved to: {output_path}")
    print(f"\nColumns: {list(df.columns)}")
    print(f"\nSample data:")
    print(df.head())


if __name__ == "__main__":
    main()

