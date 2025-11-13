import requests
from bs4 import BeautifulSoup
import time
import pandas as pd
from typing import List, Dict, Optional
import re
from urllib.parse import urljoin, urlparse
import os
from pathlib import Path


class AllRecipesScraper:
    def __init__(self):
        self.base_url = "https://www.allrecipes.com"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
    
    def search_recipes(self, query: str, max_results: int = 20) -> List[Dict]:
        search_url = f"{self.base_url}/search"
        params = {"q": query}
        
        recipes = []
        try:
            response = self.session.get(search_url, params=params, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            recipe_links = soup.find_all('a', href=re.compile(r'/recipe/\d+/'))
            
            for link in recipe_links[:max_results]:
                recipe_url = urljoin(self.base_url, link.get('href'))
                recipe_data = self.scrape_recipe_page(recipe_url)
                
                if recipe_data:
                    recipe_data['search_query'] = query
                    recipes.append(recipe_data)
                
                time.sleep(1)
            
        except requests.exceptions.RequestException as e:
            print(f"Error searching for '{query}': {e}")
        
        return recipes
    
    def scrape_recipe_page(self, url: str) -> Optional[Dict]:
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            title_elem = soup.find('h1', class_=re.compile(r'headline|recipe-title'))
            if not title_elem:
                title_elem = soup.find('h1')
            title = title_elem.get_text(strip=True) if title_elem else ''
            meal_type = self._extract_meal_type(soup, title)
            recipe_type = self._extract_recipe_type(soup, title)
            cuisine = self._extract_cuisine(soup)
            cooking_method = self._extract_cooking_method(soup, title)
            recipe_data = {
                'recipe_title': title,
                'recipe_url': url,
                'meal_type': meal_type,
                'recipe_type': recipe_type,
                'cuisine': cuisine,
                'cooking_method': cooking_method
            }
            
            return recipe_data
            
        except Exception as e:
            print(f"Error scraping recipe {url}: {e}")
            return None
    
    def _extract_meal_type(self, soup: BeautifulSoup, title: str) -> str:
        text = title.lower() + ' ' + soup.get_text().lower()
        
        if any(word in text for word in ['breakfast', 'morning', 'pancake', 'waffle', 'cereal', 'oatmeal']):
            return 'breakfast'
        elif any(word in text for word in ['lunch', 'sandwich', 'wrap', 'salad']):
            return 'lunch'
        elif any(word in text for word in ['dinner', 'supper', 'main course', 'entree']):
            return 'dinner'
        elif any(word in text for word in ['snack', 'appetizer', 'appetiser']):
            return 'snack'
        else:
            return 'dinner'  # Default
    
    def _extract_recipe_type(self, soup: BeautifulSoup, title: str) -> str:
        text = title.lower() + ' ' + soup.get_text().lower()
        
        if any(word in text for word in ['dessert', 'cake', 'cookie', 'pie', 'pudding', 'ice cream']):
            return 'dessert'
        elif any(word in text for word in ['side dish', 'side', 'accompaniment']):
            return 'side dish'
        elif any(word in text for word in ['appetizer', 'appetiser', 'starter']):
            return 'appetizer'
        elif any(word in text for word in ['soup', 'stew', 'chili']):
            return 'soup/stew'
        elif any(word in text for word in ['salad']):
            return 'salad'
        else:
            return 'main dish'  # Default
    
    def _extract_cuisine(self, soup: BeautifulSoup) -> str:
        text = soup.get_text().lower()
        
        cuisines = ['italian', 'mexican', 'asian', 'chinese', 'japanese', 'indian', 
                   'french', 'mediterranean', 'american', 'thai', 'greek']
        
        for cuisine in cuisines:
            if cuisine in text:
                return cuisine.capitalize()
        
        return 'General'
    
    def _extract_cooking_method(self, soup: BeautifulSoup, title: str) -> str:
        text = title.lower() + ' ' + soup.get_text().lower()
        
        methods = {
            'baked': ['bake', 'baking', 'oven'],
            'grilled': ['grill', 'grilled', 'bbq', 'barbecue'],
            'fried': ['fry', 'fried', 'deep-fry'],
            'roasted': ['roast', 'roasted'],
            'steamed': ['steam', 'steamed'],
            'boiled': ['boil', 'boiled'],
            'raw': ['raw', 'fresh', 'uncooked']
        }
        
        for method, keywords in methods.items():
            if any(keyword in text for keyword in keywords):
                return method
        
        return 'mixed'


def collect_recipe_categories(food_terms: List[str], max_per_term: int = 10) -> pd.DataFrame:
    scraper = AllRecipesScraper()
    all_recipes = []
    
    for term in food_terms:
        print(f"Scraping recipes for: {term}")
        recipes = scraper.search_recipes(term, max_results=max_per_term)
        all_recipes.extend(recipes)
        print(f"  Collected {len(recipes)} recipes")
        time.sleep(2)
    
    df = pd.DataFrame(all_recipes)
    return df


def main():
    food_terms = [
        'chicken', 'salmon', 'beef', 'eggs', 'milk',
        'cheese', 'yogurt', 'apple', 'banana', 'broccoli',
        'spinach', 'carrot', 'rice', 'pasta', 'bread',
        'oatmeal', 'almonds', 'peanut butter', 'avocado',
        'turkey', 'tofu', 'quinoa', 'sweet potato'
    ]
    
    print("Starting recipe data collection from AllRecipes...")
    df = collect_recipe_categories(food_terms, max_per_term=5)
    
    project_root = Path(__file__).parent.parent
    output_path = project_root / 'data' / 'raw' / 'recipe_categories.csv'
    df.to_csv(output_path, index=False)
    print(f"\nRecipe collection complete!")
    print(f"Total recipes collected: {len(df)}")
    print(f"Data saved to: {output_path}")
    print(f"\nColumns: {list(df.columns)}")
    print(f"\nSample data:")
    print(df.head())


if __name__ == "__main__":
    main()

