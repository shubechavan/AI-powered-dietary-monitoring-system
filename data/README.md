# Dataset Setup

## 1. Food-101 (for Food Recognition model)

**Download:** https://data.vision.ee.ethz.ch/cvl/datasets_extra/food-101/

```bash
# Linux/Mac
wget http://data.vision.ee.ethz.ch/cvl/food-101.tar.gz
tar -xzf food-101.tar.gz -C data/raw/

# Windows (PowerShell)
Invoke-WebRequest -Uri "http://data.vision.ee.ethz.ch/cvl/food-101.tar.gz" -OutFile "food-101.tar.gz"
tar -xzf food-101.tar.gz -C data/raw/
```

Expected structure after extraction:
```
data/raw/food-101/
  images/
    apple_pie/   pizza/   sushi/   ...  (101 folders, 1000 images each)
  meta/
    train.txt    test.txt    classes.txt
```

**Size:** ~5 GB | **Classes:** 101 | **Images:** 101,000

---

## 2. USDA FoodData Central (for Calorie Estimator + Recommender)

**Download:** https://fdc.nal.usda.gov/download-datasets.html

- Click **"Full Download of All Data Types"**
- Download **`sr_legacy_foods.zip`** (SR Legacy — most complete)
- Extract and rename the main CSV to: `data/raw/usda_nutrition.csv`

Required columns (the CSV must contain these, rename if needed):

| Column | Description |
|---|---|
| `description` | Food name (string) |
| `calories` | Energy in kcal per 100g |
| `protein_g` | Protein in grams |
| `carbs_g` | Carbohydrates in grams |
| `fat_g` | Total fat in grams |
| `fiber_g` | Dietary fiber in grams |
| `sugar_g` | Total sugars in grams |
| `sodium_mg` | Sodium in milligrams |
| `iron_mg` | Iron in milligrams |
| `calcium_mg` | Calcium in milligrams |
| `vitamin_c_mg` | Vitamin C in milligrams |

**Size:** ~50 MB | **Foods:** ~7,000 entries

---

## 3. Daily Meal Logs (for Health Models)

The health models (DeficiencyDetector, LSTM, AnomalyDetector) train on daily intake logs.

- **If you have real data:** place it at `data/processed/daily_logs.csv`
  - Columns: `user_id, day, calories, protein_g, carbs_g, fat_g, fiber_g, sugar_g, sodium_mg, iron_mg, calcium_mg, vitamin_c_mg`
- **If you don't have data yet:** the training script auto-generates 200 users × 120 days of synthetic logs.

---

## Training Order

```bash
# 1. Train food classifier (needs Food-101)
python -m src.training.train_food_classifier

# 2. Train calorie estimator (needs food classifier checkpoint + USDA CSV)
python -m src.training.train_calorie_estimator

# 3. Train health models (can use synthetic data if no real logs)
python -m src.training.train_health_model

# 4. Build recommender (needs USDA CSV)
python -m src.training.build_recommender
```
