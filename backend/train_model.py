import numpy as np
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OrdinalEncoder, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score

def generate_synthetic_dataset(n_samples=5000, random_state=42):
    """
    Generates a realistic, domain-calibrated dataset for mental health & digital wellbeing risk score (0 to 10).
    """
    np.random.seed(random_state)

    # 1. Generate core features
    age = np.random.randint(12, 65, size=n_samples)
    study_hours = np.round(np.random.uniform(0, 12, size=n_samples), 1)
    
    # Sleep hours per night (0.5 to 10 hours)
    sleep_hours = np.round(np.random.uniform(0.5, 10.0, size=n_samples), 1)
    
    # Remaining time in 24-hour day split between screen usage and physical activity
    max_remaining = np.maximum(0.5, 24.0 - study_hours - sleep_hours)
    screen_hours = np.round(np.random.uniform(0, np.minimum(16.0, max_remaining), size=n_samples), 1)
    
    remaining_for_activity = np.maximum(0.0, max_remaining - screen_hours)
    physical_activity = np.round(np.random.uniform(0, np.minimum(5.0, remaining_for_activity), size=n_samples), 1)

    daily_unlocks = np.random.randint(10, 300, size=n_samples)
    # Scale unlocks up for high screen time users
    daily_unlocks = np.clip((daily_unlocks + (screen_hours * 15)).astype(int), 10, 1000)

    stress_levels = np.random.choice(['Low', 'Medium', 'High', 'Very High'], size=n_samples, p=[0.3, 0.4, 0.2, 0.1])
    genders = np.random.choice(['Female', 'Male', 'Non-binary', 'Prefer not to say'], size=n_samples, p=[0.45, 0.45, 0.05, 0.05])
    academic_levels = np.random.choice(['School', 'Undergraduate', 'Postgraduate', 'Other'], size=n_samples, p=[0.25, 0.5, 0.2, 0.05])
    platforms = np.random.choice(['Instagram', 'YouTube', 'TikTok', 'WhatsApp', 'Facebook', 'Other'], size=n_samples)
    purposes = np.random.choice(['Entertainment', 'Education', 'Communication', 'Work', 'Other'], size=n_samples)
    countries = np.random.choice(['India', 'United States', 'United Kingdom', 'Canada', 'Other'], size=n_samples)

    # 2. Calculate Domain-Calibrated Target Risk Score (0.0 to 10.0)
    # Base risk
    risk = np.full(n_samples, 2.0)

    # Sleep impact: Sleep < 7h increases risk heavily
    sleep_deficits = np.maximum(0, 7.5 - sleep_hours)
    risk += (sleep_deficits ** 1.35) * 1.1

    # Screen time impact: Screen > 3h increases risk
    screen_excess = np.maximum(0, screen_hours - 3.0)
    risk += (screen_excess ** 1.1) * 0.45

    # Unlock frequency impact
    unlock_excess = np.maximum(0, daily_unlocks - 60) / 100.0
    risk += unlock_excess * 0.5

    # Physical activity benefit: Up to -1.2 risk reduction for exercise
    risk -= np.minimum(2.5, physical_activity) * 0.45

    # Stress level contribution
    stress_map = {'Low': 0.0, 'Medium': 1.0, 'High': 2.2, 'Very High': 3.5}
    risk += np.vectorize(stress_map.get)(stress_levels)

    # Extreme combination penalties (e.g., severe sleep deprivation + high screen time)
    extreme_combo = (sleep_hours < 4.0) & (screen_hours > 8.0)
    risk += extreme_combo * 1.8

    # Add realistic small Gaussian noise (std = 0.3)
    noise = np.random.normal(0, 0.3, size=n_samples)
    risk = np.clip(np.round(risk + noise, 2), 0.0, 10.0)

    df = pd.DataFrame({
        'Study_Hours': study_hours,
        'Age': age,
        'Avg_Daily_Usage_Hours': screen_hours,
        'Daily_Unlocks': daily_unlocks,
        'Physical_Activity_Hours': physical_activity,
        'Sleep_Hours_Per_Night': sleep_hours,
        'Stress_Level': stress_levels,
        'Gender': genders,
        'Academic_Level': academic_levels,
        'Most_Used_Platform': platforms,
        'Purpose_Of_Use': purposes,
        'Grouped_country': countries,
        'Mental_Health_Risk_Score': risk
    })

    return df

def train_and_save_model():
    print("Generating calibrated dataset...")
    df = generate_synthetic_dataset(n_samples=6000)

    X = df.drop(columns=['Mental_Health_Risk_Score'])
    y = df['Mental_Health_Risk_Score']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Preprocessors
    numeric_features = ['Study_Hours', 'Age', 'Avg_Daily_Usage_Hours', 'Daily_Unlocks', 'Physical_Activity_Hours', 'Sleep_Hours_Per_Night']
    ordinal_features = ['Stress_Level']
    categorical_features = ['Gender', 'Academic_Level', 'Most_Used_Platform', 'Purpose_Of_Use', 'Grouped_country']

    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numeric_features),
            ('ord', OrdinalEncoder(categories=[['Low', 'Medium', 'High', 'Very High']]), ordinal_features),
            ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_features)
        ]
    )

    # Model Pipeline using GradientBoostingRegressor for smooth, calibrated predictions
    model_pipeline = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('regressor', GradientBoostingRegressor(
            n_estimators=250,
            learning_rate=0.06,
            max_depth=5,
            subsample=0.85,
            random_state=42
        ))
    ])

    print("Training GradientBoostingRegressor Model...")
    model_pipeline.fit(X_train, y_train)

    # Evaluation
    y_pred = model_pipeline.predict(X_test)
    y_pred_clamped = np.clip(y_pred, 0.0, 10.0)

    mae = mean_absolute_error(y_test, y_pred_clamped)
    r2 = r2_score(y_test, y_pred_clamped)

    print(f"Model Training Complete!")
    print(f"  -> Mean Absolute Error (MAE): {mae:.4f}")
    print(f"  -> R² Score: {r2:.4f}")

    # Test extreme cases to verify calibration
    print("\n--- Verifying Predictions on Test Routines ---")

    test_cases = pd.DataFrame([
        # 1. Severe Risk Routine (1h sleep, 20h screen, 1000 unlocks)
        {
            'Study_Hours': 0, 'Age': 22, 'Avg_Daily_Usage_Hours': 18.0, 'Daily_Unlocks': 900,
            'Physical_Activity_Hours': 0, 'Sleep_Hours_Per_Night': 1.0, 'Stress_Level': 'Very High',
            'Gender': 'Female', 'Academic_Level': 'Undergraduate', 'Most_Used_Platform': 'Instagram',
            'Purpose_Of_Use': 'Entertainment', 'Grouped_country': 'India'
        },
        # 2. Healthy Balanced Routine (8h sleep, 2h screen, 40 unlocks, 1.5h activity)
        {
            'Study_Hours': 5, 'Age': 24, 'Avg_Daily_Usage_Hours': 2.0, 'Daily_Unlocks': 40,
            'Physical_Activity_Hours': 1.5, 'Sleep_Hours_Per_Night': 8.0, 'Stress_Level': 'Low',
            'Gender': 'Male', 'Academic_Level': 'Postgraduate', 'Most_Used_Platform': 'YouTube',
            'Purpose_Of_Use': 'Education', 'Grouped_country': 'India'
        }
    ])

    preds = np.clip(model_pipeline.predict(test_cases), 0.0, 10.0)
    print(f"  [1] Extreme Routine (1h sleep, 18h screen) -> Predicted Score: {preds[0]:.2f} / 10")
    print(f"  [2] Healthy Routine (8h sleep, 2h screen)   -> Predicted Score: {preds[1]:.2f} / 10")

    # Save to Mental_Health_Model.pkl
    output_file = "Mental_Health_Model.pkl"
    joblib.dump(model_pipeline, output_file)
    print(f"\nSaved calibrated model to '{output_file}' successfully!")

if __name__ == '__main__':
    train_and_save_model()
