import os
import json
import joblib
import pandas as pd
import numpy as np
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Base Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, 'car_price_pipeline.joblib')
METRICS_PATH = os.path.join(BASE_DIR, 'model_metrics.json')
CATALOG_PATH = os.path.join(BASE_DIR, 'brand_catalog.json')
DATASET_PATH = os.path.join(BASE_DIR, 'car_data_10000.csv')

# Load artifacts
print("[*] Loading ML Model and metadata...")
model = joblib.load(MODEL_PATH)

with open(METRICS_PATH, 'r', encoding='utf-8') as f:
    metrics = json.load(f)

with open(CATALOG_PATH, 'r', encoding='utf-8') as f:
    catalog = json.load(f)

# Load 10,000 dataset in memory
df_cars = pd.read_csv(DATASET_PATH)
print(f"[+] Loaded {len(df_cars)} cars from dataset.")

@app.route('/')
def home():
    brands = sorted(list(catalog.keys()))
    default_brand = 'Hyundai'
    default_models = list(catalog[default_brand]['models'].keys())
    
    stats = {
        'total_cars': len(df_cars),
        'avg_price': round(float(df_cars['selling_price'].mean()), 2),
        'min_price': round(float(df_cars['selling_price'].min()), 2),
        'max_price': round(float(df_cars['selling_price'].max()), 2),
        'r2_score': metrics.get('r2_percentage', 99.5),
        'best_model': metrics.get('best_model', 'Gradient Boosting Regressor'),
        'total_brands': len(brands)
    }
    
    return render_template(
        'index.html',
        brands=brands,
        default_brand=default_brand,
        default_models=default_models,
        stats=stats,
        catalog_json=json.dumps(catalog)
    )

@app.route('/api/models/<brand>')
def get_brand_models(brand):
    if brand in catalog:
        return jsonify({
            'success': True,
            'models': catalog[brand]['models'],
            'tier': catalog[brand].get('tier', 'mid')
        })
    return jsonify({'success': False, 'error': 'Brand not found'}), 404

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json(force=True, silent=True)
        if not data:
            data = request.form.to_dict()
        
        brand = str(data.get('brand', 'Hyundai')).strip()
        car_model = str(data.get('model', 'Creta')).strip()
        
        try:
            year = int(float(data.get('year', 2022)))
        except (ValueError, TypeError):
            year = 2022
            
        current_year = 2026
        car_age = max(0, current_year - year)
        
        fuel_type = str(data.get('fuel_type', 'Petrol')).strip()
        transmission = str(data.get('transmission', 'Manual')).strip()
        owner = str(data.get('owner', 'First Owner')).strip()
        
        try:
            km_driven = float(data.get('km_driven', 35000))
        except (ValueError, TypeError):
            km_driven = 35000.0
            
        try:
            mileage_kmpl = float(data.get('mileage_kmpl', 17.5))
        except (ValueError, TypeError):
            mileage_kmpl = 17.5
            
        try:
            engine_cc = float(data.get('engine_cc', 1497))
        except (ValueError, TypeError):
            engine_cc = 1497.0
            
        try:
            max_power_bhp = float(data.get('max_power_bhp', 114))
        except (ValueError, TypeError):
            max_power_bhp = 114.0
            
        try:
            seats = int(float(data.get('seats', 5)))
        except (ValueError, TypeError):
            seats = 5
        
        # Build DataFrame
        input_df = pd.DataFrame([{
            'brand': brand,
            'model': car_model,
            'car_age': car_age,
            'fuel_type': fuel_type,
            'transmission': transmission,
            'owner': owner,
            'km_driven': km_driven,
            'mileage_kmpl': mileage_kmpl,
            'engine_cc': engine_cc,
            'max_power_bhp': max_power_bhp,
            'seats': seats
        }])
        
        pred = model.predict(input_df)[0]
        predicted_lakhs = max(0.5, round(float(pred), 2))
        predicted_inr = int(predicted_lakhs * 100000)
        
        low_bound = round(predicted_lakhs * 0.94, 2)
        high_bound = round(predicted_lakhs * 1.06, 2)
        
        # Standard 5-year EMI calculation
        loan_amount = predicted_inr * 0.80
        monthly_rate = (9.5 / 100) / 12
        months = 60
        emi = int(loan_amount * monthly_rate * ((1 + monthly_rate) ** months) / (((1 + monthly_rate) ** months) - 1))
        
        return jsonify({
            'success': True,
            'prediction': {
                'price_lakhs': predicted_lakhs,
                'price_inr': f"{predicted_inr:,}",
                'low_bound_lakhs': low_bound,
                'high_bound_lakhs': high_bound,
                'low_bound_inr': f"{int(low_bound * 100000):,}",
                'high_bound_inr': f"{int(high_bound * 100000):,}",
                'default_emi': f"{emi:,}"
            }
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/dataset')
def get_dataset():
    try:
        page = int(request.args.get('page', 1))
        page_size = min(100, int(request.args.get('page_size', 10)))
        search = request.args.get('search', '').strip().lower()
        brand_filter = request.args.get('brand', '').strip()
        fuel_filter = request.args.get('fuel', '').strip()
        trans_filter = request.args.get('transmission', '').strip()
        
        filtered_df = df_cars
        
        if brand_filter and brand_filter != 'All':
            filtered_df = filtered_df[filtered_df['brand'] == brand_filter]
            
        if fuel_filter and fuel_filter != 'All':
            filtered_df = filtered_df[filtered_df['fuel_type'] == fuel_filter]
            
        if trans_filter and trans_filter != 'All':
            filtered_df = filtered_df[filtered_df['transmission'] == trans_filter]
            
        if search:
            mask = (
                filtered_df['brand'].str.lower().str.contains(search) |
                filtered_df['model'].str.lower().str.contains(search) |
                filtered_df['fuel_type'].str.lower().str.contains(search)
            )
            filtered_df = filtered_df[mask]
            
        total_records = len(filtered_df)
        total_pages = max(1, (total_records + page_size - 1) // page_size)
        page = min(max(1, page), total_pages)
        
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        paginated_data = filtered_df.iloc[start_idx:end_idx].to_dict(orient='records')
        
        return jsonify({
            'success': True,
            'total_records': total_records,
            'page': page,
            'page_size': page_size,
            'total_pages': total_pages,
            'cars': paginated_data
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

if __name__ == '__main__':
    print("\n" + "="*60)
    print("[*] Car Price Predictor is running!")
    print("[*] URL: http://127.0.0.1:5000")
    print("="*60 + "\n")
    app.run(debug=False, host='127.0.0.1', port=5000)
