# 🚗 AutoValuate AI - Car Price Prediction Platform

A premium, machine-learning-powered car price prediction web application trained on **10,000 comprehensive automobile records** across 12+ leading automakers (Maruti Suzuki, Hyundai, Tata, Mahindra, Toyota, BMW, Mercedes-Benz, Audi, Honda, Kia, Volkswagen, MG).

---

## ✨ Features

- 🏎️ **Instant AI Price Estimator**: Real-time valuation with live animated number count-ups in both **₹ Lakhs** and exact **Indian Rupee (INR)** formatting.
- 📉 **5-Year Resale Depreciation Forecast**: Interactive Chart.js graph displaying year-by-year value decay.
- 💳 **Smart EMI & Auto Loan Calculator**: Sliders for down payment %, interest rate (ROI), and tenure with real-time monthly EMI, total interest, and total cost breakdown.
- 🔍 **10,000 Car Dataset Explorer**: Interactive, searchable, and filterable table of all 10,000 records. Click any row to automatically load its configuration into the predictor!
- 🧠 **Dual ML Ensemble**:
  - **Gradient Boosting Regressor** ($R^2 = 99.50\%$, MAE = ₹ 0.39 Lakhs)
  - **Random Forest Regressor** ($R^2 = 99.10\%$, MAE = ₹ 0.51 Lakhs)
- 💎 **Modern Dark Luxury Glassmorphism UI**: Built with Tailwind CSS, custom glow animations, Plus Jakarta Sans typography, and FontAwesome icons.

---

## 🚀 How to Run

1. Open PowerShell or Command Prompt in this folder:
   ```powershell
   cd "C:\Users\Alok Singh\.gemini\antigravity\scratch\car-price-predictor"
   ```

2. Start the website:
   ```powershell
   python app.py
   ```

3. Open your browser and navigate to:
   ```
   http://127.0.0.1:5000
   ```

---

## 📊 Dataset & Model Architecture

- **Dataset Size**: 10,000 rows (`car_data_10000.csv`)
- **Pipeline**: `scikit-learn` `ColumnTransformer` with `StandardScaler` for numeric columns and `OneHotEncoder` for categorical columns, packaged into `car_price_pipeline.joblib`.
- **Top Price Drivers**: Max Power (BHP), Vehicle Age, Engine CC, Brand Tier, and Kilometers Driven.
