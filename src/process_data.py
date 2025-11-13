import pandas as pd
import numpy as np
from typing import Dict
import os
from pathlib import Path


def load_raw_data() -> tuple:
    project_root = Path(__file__).parent.parent
    nutrition_path = project_root / 'data' / 'raw' / 'usda_nutrition_data.csv'
    recipe_path = project_root / 'data' / 'raw' / 'recipe_categories.csv'
    
    nutrition_df = pd.read_csv(nutrition_path)
    recipe_df = pd.read_csv(recipe_path)
    return nutrition_df, recipe_df


def clean_nutrition_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df = df.drop_duplicates(subset=['fdc_id'], keep='first')
    
    nutrient_cols = ['calories', 'protein_g', 'fat_g', 'carbs_g', 'fiber_g', 
                     'sugar_g', 'sodium_mg', 'calcium_mg', 'iron_mg', 'vitamin_c_mg']
    for col in nutrient_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
    
    if 'category' in df.columns:
        df['category'] = df['category'].str.lower().str.strip()
    
    df['food_group'] = df['category'].apply(classify_food_group)
    df['protein_pct'] = (df['protein_g'] * 4 / df['calories'] * 100).replace([np.inf, -np.inf], 0)
    df['fat_pct'] = (df['fat_g'] * 9 / df['calories'] * 100).replace([np.inf, -np.inf], 0)
    df['carbs_pct'] = (df['carbs_g'] * 4 / df['calories'] * 100).replace([np.inf, -np.inf], 0)
    
    for col in ['protein_pct', 'fat_pct', 'carbs_pct']:
        df[col] = df[col].clip(0, 100)
    
    df['protein_carb_ratio'] = np.where(
        df['carbs_g'] > 0,
        df['protein_g'] / df['carbs_g'],
        0
    )
    
    df = df[df['calories'] > 0]
    
    return df


def classify_food_group(category: str) -> str:
    if pd.isna(category):
        return 'Other'
    
    category_lower = str(category).lower()
    
    if any(term in category_lower for term in ['chicken', 'salmon', 'beef', 'eggs', 'turkey', 'pork', 'fish', 'tofu']):
        return 'Protein'
    elif any(term in category_lower for term in ['milk', 'cheese', 'yogurt', 'dairy']):
        return 'Dairy'
    elif any(term in category_lower for term in ['apple', 'banana', 'orange', 'berry', 'fruit']):
        return 'Fruit'
    elif any(term in category_lower for term in ['broccoli', 'spinach', 'carrot', 'vegetable', 'lettuce', 'sweet potato']):
        return 'Vegetable'
    elif any(term in category_lower for term in ['rice', 'pasta', 'bread', 'oatmeal', 'grain', 'wheat', 'quinoa']):
        return 'Grain'
    elif any(term in category_lower for term in ['almond', 'peanut', 'nut', 'seed']):
        return 'Nuts/Seeds'
    elif any(term in category_lower for term in ['oil', 'avocado', 'butter']):
        return 'Fats/Oils'
    else:
        return 'Other'


def clean_recipe_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    
    df = df.drop_duplicates(subset=['recipe_url'], keep='first')
    
    text_cols = ['meal_type', 'recipe_type', 'cuisine', 'cooking_method']
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].str.strip().str.title()
    
    if 'search_query' in df.columns:
        df['primary_food'] = df['search_query'].str.lower().str.strip()
    
    return df


def merge_datasets(nutrition_df: pd.DataFrame, recipe_df: pd.DataFrame) -> pd.DataFrame:
    category_mapping = {
        'chicken breast': 'chicken',
        'chicken': 'chicken',
        'salmon': 'salmon',
        'beef': 'beef',
        'eggs': 'eggs',
        'milk': 'milk',
        'cheese': 'cheese',
        'yogurt': 'yogurt',
        'apple': 'apple',
        'banana': 'banana',
        'broccoli': 'broccoli',
        'spinach': 'spinach',
        'carrot': 'carrot',
        'rice': 'rice',
        'pasta': 'pasta',
        'bread': 'bread',
        'oatmeal': 'oatmeal',
        'almonds': 'almonds',
        'peanut butter': 'peanut butter',
        'avocado': 'avocado',
        'olive oil': 'olive oil',
        'turkey': 'turkey',
        'tofu': 'tofu',
        'quinoa': 'quinoa',
        'sweet potato': 'sweet potato'
    }
    
    nutrition_df['merge_key'] = nutrition_df['category'].map(category_mapping).fillna(nutrition_df['category'])
    
    recipe_agg = recipe_df.groupby('primary_food').agg({
        'meal_type': lambda x: x.mode().iloc[0] if len(x.mode()) > 0 else 'Dinner',
        'recipe_type': lambda x: x.mode().iloc[0] if len(x.mode()) > 0 else 'Main Dish',
        'cuisine': lambda x: x.mode().iloc[0] if len(x.mode()) > 0 else 'General',
        'cooking_method': lambda x: x.mode().iloc[0] if len(x.mode()) > 0 else 'Mixed'
    }).reset_index()
    recipe_agg.columns = ['merge_key', 'meal_type', 'recipe_type', 'cuisine', 'cooking_method']
    
    merged_df = nutrition_df.merge(
        recipe_agg,
        on='merge_key',
        how='left'
    )
    
    merged_df['meal_type'] = merged_df['meal_type'].fillna('Dinner')
    merged_df['recipe_type'] = merged_df['recipe_type'].fillna('Main Dish')
    merged_df['cuisine'] = merged_df['cuisine'].fillna('General')
    merged_df['cooking_method'] = merged_df['cooking_method'].fillna('Mixed')
    merged_df = merged_df.drop(columns=['merge_key'])
    
    return merged_df


def create_final_dataset() -> pd.DataFrame:
    nutrition_df, recipe_df = load_raw_data()
    
    nutrition_clean = clean_nutrition_data(nutrition_df)
    recipe_clean = clean_recipe_data(recipe_df)
    
    final_df = merge_datasets(nutrition_clean, recipe_clean)
    
    project_root = Path(__file__).parent.parent
    output_path = project_root / 'data' / 'processed' / 'final_nutrition_dataset.csv'
    final_df.to_csv(output_path, index=False)
    print(f"\nProcessed data saved to: {output_path}")
    
    print("\n=== Dataset Summary ===")
    print(f"Total observations: {len(final_df)}")
    print(f"Total features: {len(final_df.columns)}")
    print(f"\nFeatures: {list(final_df.columns)}")
    print(f"\nFood groups distribution:")
    print(final_df['food_group'].value_counts())
    print(f"\nMeal types distribution:")
    print(final_df['meal_type'].value_counts())
    print(f"\nSample data:")
    print(final_df.head())
    
    return final_df


if __name__ == "__main__":
    create_final_dataset()

