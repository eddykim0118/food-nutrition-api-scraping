# Nutrition Data Curation Project

**Research Question:** How do macronutrient profiles vary across different food categories and meal types?

This project curates an original nutrition dataset by combining data from the USDA FoodData Central API with recipe category information scraped from AllRecipes. The dataset contains 200+ observations with comprehensive nutrition features, enabling exploratory data analysis of macronutrient variations across food categories.

## Project Overview

This data science project demonstrates:
- **API Integration**: Collecting nutrition data from USDA FoodData Central API
- **Web Scraping**: Extracting recipe categories and meal types from AllRecipes
- **Data Processing**: Cleaning, merging, and enriching datasets
- **Exploratory Data Analysis**: Visualizing macronutrient patterns across food groups and meal types

## Project Structure

```
food-nutrition-api-scraping/
├── data/
│   ├── raw/              # Raw data from API and web scraping
│   └── processed/         # Cleaned and merged datasets
├── notebooks/
│   └── eda.ipynb         # Exploratory data analysis notebook
├── src/
│   ├── fdc_api.py        # USDA FoodData Central API collection script
│   ├── recipe_scraper.py # AllRecipes web scraping script
│   └── process_data.py   # Data processing and merging script
├── .env                  # Environment variables (API keys)
├── .gitignore
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## Setup Instructions

### 1. Create Virtual Environment (Recommended)

Using a virtual environment isolates project dependencies and is a Python best practice:

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
# venv\Scripts\activate
```

You should see `(venv)` in your terminal prompt when activated.

**Note:** Always activate the virtual environment before running scripts. To deactivate later, simply run `deactivate`.

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure API Key

Create a `.env` file in the project root with your USDA FoodData Central API key:

```
USDA_API_KEY=your_api_key_here
```

To obtain an API key:
1. Visit [USDA FoodData Central](https://fdc.nal.usda.gov/)
2. Sign up for a free account
3. Navigate to the API section to generate your key

### 4. Run Data Collection

**Step 1: Collect nutrition data from USDA API**

```bash
python src/fdc_api.py
```

This script will:
- Search for foods across 20 different categories
- Collect detailed nutrition information for each food item
- Save raw data to `data/raw/usda_nutrition_data.csv`

**Step 2: Scrape recipe categories from AllRecipes**

```bash
python src/recipe_scraper.py
```

This script will:
- Search AllRecipes for recipes matching food categories
- Extract meal types, recipe types, cuisine, and cooking methods
- Save raw data to `data/raw/recipe_categories.csv`

**Step 3: Process and merge datasets**

```bash
python src/process_data.py
```

This script will:
- Clean and standardize both datasets
- Merge nutrition data with recipe categories
- Create derived features (macronutrient percentages, ratios)
- Save final dataset to `data/processed/final_nutrition_dataset.csv`

### 5. Run Exploratory Data Analysis

Open the Jupyter notebook:

```bash
jupyter notebook notebooks/eda.ipynb
```

Or use JupyterLab:

```bash
jupyter lab notebooks/eda.ipynb
```

## Dataset Description

### Features

The final dataset includes the following features:

**Basic Information:**
- `fdc_id`: FoodData Central unique identifier
- `description`: Food item name/description
- `category`: Original search category
- `food_group`: Classified food group (Protein, Dairy, Fruit, Vegetable, Grain, Nuts/Seeds, Fats/Oils, Other)

**Nutrition Data (per 100g):**
- `calories`: Energy content (kcal)
- `protein_g`: Protein content (grams)
- `fat_g`: Total fat content (grams)
- `carbs_g`: Carbohydrate content (grams)
- `fiber_g`: Dietary fiber (grams)
- `sugar_g`: Total sugars (grams)
- `sodium_mg`: Sodium content (milligrams)
- `calcium_mg`: Calcium content (milligrams)
- `iron_mg`: Iron content (milligrams)
- `vitamin_c_mg`: Vitamin C content (milligrams)

**Derived Features:**
- `protein_pct`: Protein as percentage of total calories
- `fat_pct`: Fat as percentage of total calories
- `carbs_pct`: Carbohydrates as percentage of total calories
- `protein_carb_ratio`: Ratio of protein to carbohydrates

**Recipe Context (from web scraping):**
- `meal_type`: Breakfast, Lunch, Dinner, or Snack
- `recipe_type`: Main dish, Side dish, Dessert, Soup/stew, Salad, Appetizer
- `cuisine`: Cuisine type (Italian, Mexican, Asian, etc.)
- `cooking_method`: Primary cooking method (Baked, Grilled, Fried, etc.)

### Dataset Size

- **Target**: 200+ observations
- **Features**: 20+ features (exceeds 5+ requirement)
- **Coverage**: Multiple food categories across major food groups

## Key Findings

The exploratory data analysis reveals:

1. **Food Group Patterns**: Protein-rich foods (meat, dairy) show distinct macronutrient profiles compared to carbohydrate-rich foods (grains, fruits)

2. **Meal Type Variations**: Different meal types (breakfast, lunch, dinner) exhibit varying macronutrient distributions

3. **Macronutrient Relationships**: Strong correlations exist between certain nutrients, with clear patterns across food groups

4. **Diversity**: The dataset captures nutritional diversity across major food categories, enabling comprehensive analysis

## Technical Details

### API Usage

- **USDA FoodData Central API**: RESTful API providing comprehensive nutrition data
- **Rate Limiting**: Scripts include appropriate delays to respect API limits
- **Data Types**: Focus on "Foundation" and "SR Legacy" data types for comprehensive nutrition information

### Web Scraping

- **Target Site**: AllRecipes.com
- **Ethics**: Scripts include rate limiting and respect robots.txt
- **Data Extraction**: Uses BeautifulSoup for HTML parsing
- **Error Handling**: Robust error handling for network issues and parsing errors

### Data Processing

- **Cleaning**: Handles missing values, duplicates, and data type conversions
- **Feature Engineering**: Creates derived features (percentages, ratios)
- **Merging**: Intelligent merging based on food category matching
- **Validation**: Data quality checks and summary statistics

## Dependencies

- `requests`: HTTP library for API calls
- `pandas`: Data manipulation and analysis
- `numpy`: Numerical computing
- `beautifulsoup4`: HTML parsing for web scraping
- `matplotlib`: Plotting and visualization
- `seaborn`: Statistical data visualization
- `jupyter`: Interactive notebook environment
- `python-dotenv`: Environment variable management
- `lxml`: XML/HTML parser

## Usage Notes

- **API Key**: Keep your API key secure and never commit it to version control
- **Rate Limiting**: The scripts include delays to avoid overwhelming servers
- **Data Updates**: Re-run collection scripts to update the dataset with latest data
- **Customization**: Modify food categories in `fdc_api.py` to focus on specific food types

## Future Enhancements

Potential improvements:
- Expand to more food categories for broader coverage
- Add more recipe sources for richer context data
- Implement automated data quality checks
- Create interactive visualizations
- Add statistical modeling (clustering, regression)

## License

This project is for educational purposes as part of a data science course assignment.

## Author

Created for STAT 386 - Data Science Assignment

## Acknowledgments

- USDA FoodData Central for providing comprehensive nutrition data
- AllRecipes for recipe information
- Python open-source community for excellent data science tools

