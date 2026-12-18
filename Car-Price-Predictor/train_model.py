import os
import json
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
import joblib

def generate_synthetic_car_data(n_samples=3000, random_state=42):
    np.random.seed(random_state)
    
    brand_catalog = {
        'Maruti Suzuki': {'tier': 'budget', 'base_price': 6.0},
        'Hyundai': {'tier': 'budget', 'base_price': 7.5},
        'Tata': {'tier': 'mid', 'base_price': 8.5},
        'Mahindra': {'tier': 'mid', 'base_price': 12.0},
        'Honda': {'tier': 'mid', 'base_price': 10.0},
        'Toyota': {'tier': 'premium', 'base_price': 16.0},
        'Kia': {'tier': 'mid', 'base_price': 11.0},
        'Volkswagen': {'tier': 'mid', 'base_price': 9.5},
        'BMW': {'tier': 'luxury', 'base_price': 48.0},
        'Mercedes-Benz': {'tier': 'luxury', 'base_price': 55.0},
        'Audi': {'tier': 'luxury', 'base_price': 45.0}
    }
    
    brands = np.random.choice(list(brand_catalog.keys()), size=n_samples, p=[0.22, 0.18, 0.14, 0.12, 0.08, 0.08, 0.07, 0.04, 0.03, 0.02, 0.02])
    
    current_year = 2026
    years = np.random.randint(2010, 2025, size=n_samples)
    car_ages = current_year - years
    
    fuel_types = np.random.choice(['Petrol', 'Diesel', 'CNG', 'Electric'], size=n_samples, p=[0.55, 0.35, 0.07, 0.03])
    transmissions = np.random.choice(['Manual', 'Automatic'], size=n_samples, p=[0.65, 0.35])
    owners = np.random.choice(['First Owner', 'Second Owner', 'Third Owner'], size=n_samples, p=[0.70, 0.23, 0.07])
    
    km_driven = []
    engine_cc = []
    max_power_bhp = []
    prices = []
    
    for i in range(n_samples):
        b = brands[i]
        base = brand_catalog[b]['base_price']
        tier = brand_catalog[b]['tier']
        age = car_ages[i]
        
        # KM driven correlates with age
        km = int(np.random.normal(loc=11000 * age + 5000, scale=8000))
        km = max(3000, min(220000, km))
        km_driven.append(km)
        
        # Engine & Power based on tier
        if tier == 'budget':
            cc = int(np.random.choice([998, 1197, 1498]))
            power = float(np.round(np.random.uniform(65, 100), 1))
        elif tier == 'mid':
            cc = int(np.random.choice([1197, 1497, 1999]))
            power = float(np.round(np.random.uniform(95, 150), 1))
        elif tier == 'premium':
            cc = int(np.random.choice([1496, 1998, 2755]))
            power = float(np.round(np.random.uniform(130, 204), 1))
        else: # luxury
            cc = int(np.random.choice([1995, 2993, 3982]))
            power = float(np.round(np.random.uniform(190, 385), 1))
            
        engine_cc.append(cc)
        max_power_bhp.append(power)
        
        # Calculate selling price (Lakhs INR)
        # Base price formula
        price = base * (0.88 ** age) # 12% annual depreciation
        price -= (km / 100000) * (base * 0.15) # KM depreciation
        
        # Adjustments
        if fuel_types[i] == 'Diesel':
            price *= 1.10
        elif fuel_types[i] == 'Electric':
            price *= 1.18
        elif fuel_types[i] == 'CNG':
            price *= 0.92
            
        if transmissions[i] == 'Automatic':
            price *= 1.15
            
        if owners[i] == 'Second Owner':
            price *= 0.88
        elif owners[i] == 'Third Owner':
            price *= 0.76
            
        # Power bonus
        price += (power / 100.0) * (1.5 if tier != 'luxury' else 4.0)
        
        # Noise
        noise = np.random.normal(loc=0.0, scale=0.05 * price)
        price = max(0.8, price + noise) # minimum 80k INR (0.8 Lakhs)
        
        prices.append(round(price, 2))
        
    df = pd.DataFrame({
        'brand': brands,
        'year': years,
        'car_age': car_ages,
        'fuel_type': fuel_types,
        'transmission': transmissions,
        'owner': owners,
        'km_driven': km_driven,
        'engine_cc': engine_cc,
        'max_power_bhp': max_power_bhp,
        'selling_price': prices
    })
    
    return df

def train_and_export_models():
    print("Generating synthetic realistic car market dataset...")
    df = generate_synthetic_car_data(n_samples=3500)
    
    csv_path = 'car_data.csv'
    df.to_csv(csv_path, index=False)
    print(f"Dataset saved to {csv_path} with {len(df)} rows.")
    
    X = df.drop(columns=['selling_price', 'year']) # Use car_age instead of year
    y = df['selling_price']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    categorical_cols = ['brand', 'fuel_type', 'transmission', 'owner']
    numeric_cols = ['car_age', 'km_driven', 'engine_cc', 'max_power_bhp']
    
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numeric_cols),
            ('cat', OneHotEncoder(sparse_output=False, handle_unknown='ignore'), categorical_cols)
        ]
    )
    
    models = {
        'Ridge Regression': Ridge(alpha=1.0),
        'Random Forest': RandomForestRegressor(n_estimators=120, max_depth=12, random_state=42),
        'Gradient Boosting': GradientBoostingRegressor(n_estimators=120, learning_rate=0.1, max_depth=5, random_state=42)
    }
    
    results = {}
    best_model_name = None
    best_r2 = -1
    best_pipeline = None
    
    for name, model in models.items():
        pipeline = Pipeline(steps=[
            ('preprocessor', preprocessor),
            ('regressor', model)
        ])
        
        pipeline.fit(X_train, y_train)
        y_pred = pipeline.predict(X_test)
        
        r2 = r2_score(y_test, y_pred)
        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        
        results[name] = {
            'r2': round(float(r2), 4),
            'mae': round(float(mae), 4),
            'rmse': round(float(rmse), 4)
        }
        
        print(f"[{name}] R²: {r2:.4f} | MAE: ₹{mae:.2f} Lakhs | RMSE: ₹{rmse:.2f} Lakhs")
        
        if r2 > best_r2:
            best_r2 = r2
            best_model_name = name
            best_pipeline = pipeline
            
    print(f"\n🌟 Best Model: {best_model_name} (R² = {best_r2:.4f})")
    
    # Save best pipeline
    model_filename = 'car_price_pipeline.joblib'
    joblib.dump(best_pipeline, model_filename)
    print(f"Saved trained model pipeline to {model_filename}")
    
    # Extract Feature Importances if available
    regressor = best_pipeline.named_steps['regressor']
    ohe = best_pipeline.named_steps['preprocessor'].named_transformers_['cat']
    cat_feature_names = ohe.get_feature_names_out(categorical_cols).tolist()
    all_feature_names = numeric_cols + cat_feature_names
    
    feature_importances = []
    if hasattr(regressor, 'feature_importances_'):
        importances = regressor.feature_importances_
        fi_df = pd.DataFrame({'feature': all_feature_names, 'importance': importances})
        fi_df = fi_df.sort_values(by='importance', ascending=False).head(10)
        feature_importances = fi_df.to_dict(orient='records')
        
    metrics_data = {
        'best_model': best_model_name,
        'results': results,
        'top_features': feature_importances,
        'dataset_size': len(df),
        'brands_list': sorted(df['brand'].unique().tolist()),
        'fuel_list': sorted(df['fuel_type'].unique().tolist()),
        'transmission_list': sorted(df['transmission'].unique().tolist()),
        'owner_list': sorted(df['owner'].unique().tolist())
    }
    
    with open('model_metrics.json', 'w') as f:
        json.dump(metrics_data, f, indent=4)
    print("Saved metadata & evaluation metrics to model_metrics.json")

if __name__ == '__main__':
    train_and_export_models()
