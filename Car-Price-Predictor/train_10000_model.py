import os
import json
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
import joblib

def generate_10000_car_dataset(n_samples=10000, random_state=42):
    np.random.seed(random_state)
    
    brand_catalog = {
        'Maruti Suzuki': {
            'tier': 'budget',
            'models': {
                'Swift': {'base_price': 6.5, 'cc': 1197, 'bhp': 89, 'fuel': ['Petrol', 'CNG'], 'kmpl': 22.4, 'seats': 5},
                'Baleno': {'base_price': 7.5, 'cc': 1197, 'bhp': 89, 'fuel': ['Petrol', 'CNG'], 'kmpl': 22.3, 'seats': 5},
                'Brezza': {'base_price': 9.5, 'cc': 1462, 'bhp': 102, 'fuel': ['Petrol', 'CNG'], 'kmpl': 19.8, 'seats': 5},
                'Dzire': {'base_price': 7.0, 'cc': 1197, 'bhp': 89, 'fuel': ['Petrol', 'CNG'], 'kmpl': 22.6, 'seats': 5},
                'Ertiga': {'base_price': 10.0, 'cc': 1462, 'bhp': 102, 'fuel': ['Petrol', 'CNG'], 'kmpl': 20.5, 'seats': 7},
                'Grand Vitara': {'base_price': 13.0, 'cc': 1462, 'bhp': 102, 'fuel': ['Petrol', 'Hybrid', 'CNG'], 'kmpl': 27.9, 'seats': 5}
            }
        },
        'Hyundai': {
            'tier': 'budget',
            'models': {
                'i20': {'base_price': 8.0, 'cc': 1197, 'bhp': 87, 'fuel': ['Petrol'], 'kmpl': 20.0, 'seats': 5},
                'Venue': {'base_price': 9.2, 'cc': 1197, 'bhp': 118, 'fuel': ['Petrol', 'Diesel'], 'kmpl': 18.1, 'seats': 5},
                'Creta': {'base_price': 13.5, 'cc': 1497, 'bhp': 114, 'fuel': ['Petrol', 'Diesel'], 'kmpl': 17.5, 'seats': 5},
                'Verna': {'base_price': 12.5, 'cc': 1497, 'bhp': 158, 'fuel': ['Petrol'], 'kmpl': 19.0, 'seats': 5},
                'Alcazar': {'base_price': 17.0, 'cc': 1493, 'bhp': 114, 'fuel': ['Petrol', 'Diesel'], 'kmpl': 18.0, 'seats': 7},
                'Tucson': {'base_price': 30.0, 'cc': 1999, 'bhp': 184, 'fuel': ['Petrol', 'Diesel'], 'kmpl': 15.3, 'seats': 5}
            }
        },
        'Tata': {
            'tier': 'mid',
            'models': {
                'Punch': {'base_price': 6.8, 'cc': 1199, 'bhp': 87, 'fuel': ['Petrol', 'CNG', 'Electric'], 'kmpl': 20.0, 'seats': 5},
                'Altroz': {'base_price': 7.8, 'cc': 1199, 'bhp': 88, 'fuel': ['Petrol', 'Diesel', 'CNG'], 'kmpl': 19.3, 'seats': 5},
                'Nexon': {'base_price': 10.5, 'cc': 1199, 'bhp': 118, 'fuel': ['Petrol', 'Diesel', 'Electric'], 'kmpl': 17.4, 'seats': 5},
                'Harrier': {'base_price': 17.5, 'cc': 1956, 'bhp': 168, 'fuel': ['Diesel'], 'kmpl': 16.8, 'seats': 5},
                'Safari': {'base_price': 19.0, 'cc': 1956, 'bhp': 168, 'fuel': ['Diesel'], 'kmpl': 16.3, 'seats': 7}
            }
        },
        'Mahindra': {
            'tier': 'mid',
            'models': {
                'Bolero': {'base_price': 9.8, 'cc': 1498, 'bhp': 75, 'fuel': ['Diesel'], 'kmpl': 16.0, 'seats': 7},
                'Thar': {'base_price': 14.5, 'cc': 1997, 'bhp': 150, 'fuel': ['Petrol', 'Diesel'], 'kmpl': 15.2, 'seats': 4},
                'Scorpio-N': {'base_price': 16.0, 'cc': 2184, 'bhp': 172, 'fuel': ['Petrol', 'Diesel'], 'kmpl': 15.5, 'seats': 7},
                'XUV700': {'base_price': 18.5, 'cc': 2184, 'bhp': 197, 'fuel': ['Petrol', 'Diesel'], 'kmpl': 16.0, 'seats': 7},
                'XUV300': {'base_price': 9.8, 'cc': 1197, 'bhp': 109, 'fuel': ['Petrol', 'Diesel'], 'kmpl': 18.2, 'seats': 5}
            }
        },
        'Honda': {
            'tier': 'mid',
            'models': {
                'Amaze': {'base_price': 7.6, 'cc': 1199, 'bhp': 89, 'fuel': ['Petrol', 'Diesel'], 'kmpl': 18.6, 'seats': 5},
                'City': {'base_price': 12.8, 'cc': 1498, 'bhp': 119, 'fuel': ['Petrol', 'Hybrid'], 'kmpl': 18.4, 'seats': 5},
                'Elevate': {'base_price': 13.2, 'cc': 1498, 'bhp': 119, 'fuel': ['Petrol'], 'kmpl': 16.9, 'seats': 5}
            }
        },
        'Toyota': {
            'tier': 'premium',
            'models': {
                'Glanza': {'base_price': 7.8, 'cc': 1197, 'bhp': 89, 'fuel': ['Petrol', 'CNG'], 'kmpl': 22.3, 'seats': 5},
                'Urban Cruiser': {'base_price': 12.5, 'cc': 1462, 'bhp': 102, 'fuel': ['Petrol', 'Hybrid'], 'kmpl': 27.9, 'seats': 5},
                'Innova Crysta': {'base_price': 22.0, 'cc': 2393, 'bhp': 148, 'fuel': ['Diesel'], 'kmpl': 15.1, 'seats': 7},
                'Fortuner': {'base_price': 36.0, 'cc': 2755, 'bhp': 201, 'fuel': ['Petrol', 'Diesel'], 'kmpl': 14.4, 'seats': 7},
                'Camry': {'base_price': 46.0, 'cc': 2487, 'bhp': 215, 'fuel': ['Hybrid'], 'kmpl': 19.1, 'seats': 5}
            }
        },
        'Kia': {
            'tier': 'mid',
            'models': {
                'Sonet': {'base_price': 8.8, 'cc': 1197, 'bhp': 118, 'fuel': ['Petrol', 'Diesel'], 'kmpl': 18.7, 'seats': 5},
                'Seltos': {'base_price': 13.8, 'cc': 1497, 'bhp': 158, 'fuel': ['Petrol', 'Diesel'], 'kmpl': 17.0, 'seats': 5},
                'Carens': {'base_price': 12.0, 'cc': 1497, 'bhp': 158, 'fuel': ['Petrol', 'Diesel'], 'kmpl': 16.5, 'seats': 7},
                'EV6': {'base_price': 60.0, 'cc': 0, 'bhp': 320, 'fuel': ['Electric'], 'kmpl': 35.0, 'seats': 5}
            }
        },
        'Volkswagen': {
            'tier': 'mid',
            'models': {
                'Polo': {'base_price': 7.5, 'cc': 999, 'bhp': 108, 'fuel': ['Petrol'], 'kmpl': 18.2, 'seats': 5},
                'Virtus': {'base_price': 13.0, 'cc': 1498, 'bhp': 148, 'fuel': ['Petrol'], 'kmpl': 18.6, 'seats': 5},
                'Taigun': {'base_price': 13.5, 'cc': 1498, 'bhp': 148, 'fuel': ['Petrol'], 'kmpl': 17.8, 'seats': 5},
                'Tiguan': {'base_price': 35.0, 'cc': 1984, 'bhp': 187, 'fuel': ['Petrol'], 'kmpl': 13.5, 'seats': 5}
            }
        },
        'BMW': {
            'tier': 'luxury',
            'models': {
                'X1': {'base_price': 48.0, 'cc': 1995, 'bhp': 148, 'fuel': ['Petrol', 'Diesel'], 'kmpl': 16.3, 'seats': 5},
                '3 Series': {'base_price': 60.0, 'cc': 1998, 'bhp': 255, 'fuel': ['Petrol', 'Diesel'], 'kmpl': 15.3, 'seats': 5},
                '5 Series': {'base_price': 72.0, 'cc': 1995, 'bhp': 261, 'fuel': ['Petrol', 'Diesel'], 'kmpl': 14.8, 'seats': 5},
                'X5': {'base_price': 96.0, 'cc': 2993, 'bhp': 375, 'fuel': ['Petrol', 'Diesel'], 'kmpl': 12.0, 'seats': 5}
            }
        },
        'Mercedes-Benz': {
            'tier': 'luxury',
            'models': {
                'A-Class': {'base_price': 46.0, 'cc': 1332, 'bhp': 161, 'fuel': ['Petrol', 'Diesel'], 'kmpl': 17.5, 'seats': 5},
                'C-Class': {'base_price': 62.0, 'cc': 1993, 'bhp': 201, 'fuel': ['Petrol', 'Diesel'], 'kmpl': 16.9, 'seats': 5},
                'E-Class': {'base_price': 76.0, 'cc': 1991, 'bhp': 194, 'fuel': ['Petrol', 'Diesel'], 'kmpl': 15.0, 'seats': 5},
                'GLC': {'base_price': 74.0, 'cc': 1993, 'bhp': 255, 'fuel': ['Petrol', 'Diesel'], 'kmpl': 14.7, 'seats': 5}
            }
        },
        'Audi': {
            'tier': 'luxury',
            'models': {
                'Q3': {'base_price': 44.0, 'cc': 1984, 'bhp': 187, 'fuel': ['Petrol'], 'kmpl': 14.9, 'seats': 5},
                'A4': {'base_price': 46.0, 'cc': 1984, 'bhp': 201, 'fuel': ['Petrol'], 'kmpl': 17.4, 'seats': 5},
                'A6': {'base_price': 65.0, 'cc': 1984, 'bhp': 241, 'fuel': ['Petrol'], 'kmpl': 14.0, 'seats': 5},
                'Q7': {'base_price': 88.0, 'cc': 2995, 'bhp': 335, 'fuel': ['Petrol'], 'kmpl': 11.2, 'seats': 7}
            }
        },
        'MG': {
            'tier': 'mid',
            'models': {
                'Astor': {'base_price': 10.5, 'cc': 1498, 'bhp': 108, 'fuel': ['Petrol'], 'kmpl': 15.4, 'seats': 5},
                'Hector': {'base_price': 15.5, 'cc': 1451, 'bhp': 141, 'fuel': ['Petrol', 'Diesel'], 'kmpl': 14.2, 'seats': 5},
                'ZS EV': {'base_price': 22.0, 'cc': 0, 'bhp': 174, 'fuel': ['Electric'], 'kmpl': 32.0, 'seats': 5}
            }
        }
    }
    
    brand_keys = list(brand_catalog.keys())
    # Realistic market share probabilities in India/Global used car market
    brand_probs = [0.24, 0.17, 0.14, 0.12, 0.08, 0.08, 0.06, 0.04, 0.025, 0.025, 0.015, 0.005]
    brand_probs = np.array(brand_probs) / np.sum(brand_probs)
    
    current_year = 2026
    
    brands = []
    models = []
    years = []
    car_ages = []
    fuel_types = []
    transmissions = []
    owners = []
    km_driven = []
    mileage_list = []
    engine_cc_list = []
    max_power_list = []
    seats_list = []
    prices = []
    
    # Pre-select brands according to distribution
    chosen_brands = np.random.choice(brand_keys, size=n_samples, p=brand_probs)
    
    for i in range(n_samples):
        b = chosen_brands[i]
        b_info = brand_catalog[b]
        model_names = list(b_info['models'].keys())
        m = np.random.choice(model_names)
        m_info = b_info['models'][m]
        
        # Year distribution: 2011 to 2025
        # Skew slightly towards recent years (2018-2023)
        year_weights = np.linspace(0.4, 1.8, 15)
        year_weights /= year_weights.sum()
        yr = int(np.random.choice(np.arange(2011, 2026), p=year_weights))
        age = current_year - yr
        
        # Fuel
        possible_fuels = m_info['fuel']
        fuel = np.random.choice(possible_fuels)
        
        # Transmission
        if b_info['tier'] == 'luxury':
            trans = 'Automatic'
        else:
            trans = np.random.choice(['Manual', 'Automatic'], p=[0.62, 0.38])
            
        # Owner count
        if age <= 2:
            owner = np.random.choice(['First Owner', 'Second Owner'], p=[0.92, 0.08])
        elif age <= 6:
            owner = np.random.choice(['First Owner', 'Second Owner', 'Third Owner'], p=[0.72, 0.23, 0.05])
        else:
            owner = np.random.choice(['First Owner', 'Second Owner', 'Third Owner', 'Fourth & Above'], p=[0.45, 0.38, 0.13, 0.04])
            
        # Kilometers driven (strongly correlated with age and fuel type)
        annual_km = np.random.uniform(9000, 16000) if fuel == 'Diesel' else np.random.uniform(6000, 13000)
        km = int(age * annual_km + np.random.normal(0, 4000))
        km = max(1500, min(250000, km))
        
        # Engine CC and Power
        engine_cc = m_info['cc']
        if engine_cc > 0:
            engine_cc = int(engine_cc + np.random.choice([-10, 0, 10]))
        power = float(np.round(m_info['bhp'] + np.random.uniform(-3, 3), 1))
        mileage = float(np.round(m_info['kmpl'] + np.random.uniform(-1.5, 1.5), 1))
        seats = m_info['seats']
        
        # Price Calculation (in INR Lakhs)
        base = m_info['base_price']
        
        # Depreciation curve:
        # Year 1: ~15% drop, subsequent years: ~10% drop per year
        depr_factor = (0.85) * (0.90 ** (age - 1)) if age >= 1 else 0.94
        
        # High reliability / brand retention adjustments
        if b in ['Toyota', 'Honda']:
            depr_factor *= 1.10 # Retains value better
        elif b in ['BMW', 'Mercedes-Benz', 'Audi']:
            depr_factor *= 0.90 # Luxury depreciates faster percentage-wise
            
        estimated_price = base * depr_factor
        
        # Kilometers deduction
        km_deduction_pct = min(0.35, (km / 100000.0) * 0.12)
        estimated_price *= (1.0 - km_deduction_pct)
        
        # Transmission bonus
        if trans == 'Automatic':
            estimated_price += base * 0.06
            
        # Fuel adjustments
        if fuel == 'Diesel':
            estimated_price *= 1.05
        elif fuel == 'Hybrid':
            estimated_price *= 1.08
        elif fuel == 'Electric':
            estimated_price *= 1.02
        elif fuel == 'CNG':
            estimated_price *= 0.95
            
        # Owner penalty
        if owner == 'Second Owner':
            estimated_price *= 0.88
        elif owner == 'Third Owner':
            estimated_price *= 0.77
        elif owner == 'Fourth & Above':
            estimated_price *= 0.65
            
        # Realistic market variance
        noise = np.random.normal(loc=0.0, scale=0.04 * estimated_price)
        final_price = max(0.9, estimated_price + noise)
        final_price = round(final_price, 2)
        
        brands.append(b)
        models.append(m)
        years.append(yr)
        car_ages.append(age)
        fuel_types.append(fuel)
        transmissions.append(trans)
        owners.append(owner)
        km_driven.append(km)
        mileage_list.append(mileage)
        engine_cc_list.append(engine_cc)
        max_power_list.append(power)
        seats_list.append(seats)
        prices.append(final_price)
        
    df = pd.DataFrame({
        'brand': brands,
        'model': models,
        'year': years,
        'car_age': car_ages,
        'fuel_type': fuel_types,
        'transmission': transmissions,
        'owner': owners,
        'km_driven': km_driven,
        'mileage_kmpl': mileage_list,
        'engine_cc': engine_cc_list,
        'max_power_bhp': max_power_list,
        'seats': seats_list,
        'selling_price': prices
    })
    
    return df, brand_catalog

def train_and_export_models():
    print("[*] Generating realistic 10,000 car dataset...")
    df, brand_catalog = generate_10000_car_dataset(n_samples=10000)
    
    csv_path = 'car_data_10000.csv'
    df.to_csv(csv_path, index=False)
    print(f"[+] Successfully generated and saved {len(df)} car records to {csv_path}!")
    
    # Also save brand catalog as json for frontend auto-complete and presets
    with open('brand_catalog.json', 'w') as f:
        json.dump(brand_catalog, f, indent=4)
    print("[+] Brand catalog exported to brand_catalog.json")
    
    # Feature columns
    feature_cols = ['brand', 'model', 'car_age', 'fuel_type', 'transmission', 'owner', 
                    'km_driven', 'mileage_kmpl', 'engine_cc', 'max_power_bhp', 'seats']
    
    X = df[feature_cols]
    y = df['selling_price']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.15, random_state=42)
    
    categorical_cols = ['brand', 'model', 'fuel_type', 'transmission', 'owner']
    numeric_cols = ['car_age', 'km_driven', 'mileage_kmpl', 'engine_cc', 'max_power_bhp', 'seats']
    
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numeric_cols),
            ('cat', OneHotEncoder(sparse_output=False, handle_unknown='ignore'), categorical_cols)
        ]
    )
    
    print("[*] Training Machine Learning Models on 10,000 data points...")
    
    models = {
        'Random Forest Regressor': RandomForestRegressor(n_estimators=150, max_depth=16, random_state=42, n_jobs=-1),
        'Gradient Boosting Regressor': GradientBoostingRegressor(n_estimators=160, learning_rate=0.08, max_depth=6, random_state=42)
    }
    
    results = {}
    best_model_name = None
    best_r2 = -1
    best_pipeline = None
    
    for name, model in models.items():
        print(f"   Training {name}...")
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
            'mae': round(float(mae), 3),
            'rmse': round(float(rmse), 3)
        }
        
        print(f"   [RESULT] [{name}] R2: {r2:.4f} | MAE: Rs {mae:.2f} Lakhs | RMSE: Rs {rmse:.2f} Lakhs")
        
        if r2 > best_r2:
            best_r2 = r2
            best_model_name = name
            best_pipeline = pipeline
            
    print(f"\n[+] Champion Model: {best_model_name} with Accuracy/R2 = {best_r2 * 100:.2f}%")
    
    model_filename = 'car_price_pipeline.joblib'
    joblib.dump(best_pipeline, model_filename)
    print(f"[+] Model pipeline persisted to {model_filename}")
    
    # Feature importances extraction
    regressor = best_pipeline.named_steps['regressor']
    ohe = best_pipeline.named_steps['preprocessor'].named_transformers_['cat']
    cat_feature_names = ohe.get_feature_names_out(categorical_cols).tolist()
    all_feature_names = numeric_cols + cat_feature_names
    
    top_features = []
    if hasattr(regressor, 'feature_importances_'):
        importances = regressor.feature_importances_
        fi_df = pd.DataFrame({'feature': all_feature_names, 'importance': importances})
        fi_df = fi_df.sort_values(by='importance', ascending=False).head(12)
        top_features = fi_df.to_dict(orient='records')
        
    metrics_data = {
        'best_model': best_model_name,
        'r2_percentage': round(best_r2 * 100, 2),
        'results': results,
        'top_features': top_features,
        'dataset_size': len(df),
        'num_brands': int(df['brand'].nunique()),
        'num_models': int(df['model'].nunique()),
        'avg_price': round(float(df['selling_price'].mean()), 2),
        'min_price': round(float(df['selling_price'].min()), 2),
        'max_price': round(float(df['selling_price'].max()), 2),
        'brands_list': sorted(df['brand'].unique().tolist()),
        'fuel_list': sorted(df['fuel_type'].unique().tolist()),
        'transmission_list': sorted(df['transmission'].unique().tolist()),
        'owner_list': sorted(df['owner'].unique().tolist())
    }
    
    with open('model_metrics.json', 'w') as f:
        json.dump(metrics_data, f, indent=4)
    print("[+] Model metadata & evaluation saved to model_metrics.json")

if __name__ == '__main__':
    train_and_export_models()
