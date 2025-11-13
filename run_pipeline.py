#!/usr/bin/env python3
"""
Main pipeline script to run the complete data collection and processing workflow.

This script orchestrates:
1. USDA API data collection
2. Recipe web scraping
3. Data processing and merging
"""

import sys
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def check_env():
    """Check if required environment variables are set."""
    if not os.getenv('USDA_API_KEY'):
        print("ERROR: USDA_API_KEY not found in environment variables.")
        print("Please create a .env file with your API key:")
        print("  USDA_API_KEY=your_api_key_here")
        return False
    return True

def main():
    """Run the complete data collection pipeline."""
    print("="*60)
    print("Nutrition Data Curation Pipeline")
    print("="*60)
    
    # Check environment
    if not check_env():
        sys.exit(1)
    
    # Create data directories if they don't exist
    os.makedirs('data/raw', exist_ok=True)
    os.makedirs('data/processed', exist_ok=True)
    
    print("\n[1/3] Collecting nutrition data from USDA FoodData Central API...")
    print("-" * 60)
    try:
        from fdc_api import main as collect_nutrition
        collect_nutrition()
    except Exception as e:
        print(f"ERROR in API collection: {e}")
        sys.exit(1)
    
    print("\n[2/3] Scraping recipe categories from AllRecipes...")
    print("-" * 60)
    try:
        from recipe_scraper import main as scrape_recipes
        scrape_recipes()
    except Exception as e:
        print(f"ERROR in recipe scraping: {e}")
        sys.exit(1)
    
    print("\n[3/3] Processing and merging datasets...")
    print("-" * 60)
    try:
        from process_data import create_final_dataset
        create_final_dataset()
    except Exception as e:
        print(f"ERROR in data processing: {e}")
        sys.exit(1)
    
    print("\n" + "="*60)
    print("Pipeline completed successfully!")
    print("="*60)
    print("\nNext steps:")
    print("1. Review the processed dataset: data/processed/final_nutrition_dataset.csv")
    print("2. Open the EDA notebook: jupyter notebook notebooks/eda.ipynb")
    print("3. Explore the visualizations and findings")

if __name__ == "__main__":
    main()

