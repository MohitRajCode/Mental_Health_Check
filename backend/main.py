import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import joblib

from pydantic import BaseModel, Field, model_validator

class PredictionRequest(BaseModel):
    Study_Hours: float = Field(ge=0, le=24)
    Age: int = Field(ge=12, le=100)
    Avg_Daily_Usage_Hours: float = Field(ge=0, le=24)
    Daily_Unlocks: int = Field(ge=0, le=1000)
    Physical_Activity_Hours: float = Field(ge=0, le=24)
    Sleep_Hours_Per_Night: float = Field(ge=0, le=24)
    Stress_Level: str
    Gender: str
    Academic_Level: str
    Most_Used_Platform: str
    Purpose_Of_Use: str
    Grouped_country: str

    @model_validator(mode="after")
    def validate_daily_hours(self):
        total = (
            self.Study_Hours
            + self.Avg_Daily_Usage_Hours
            + self.Physical_Activity_Hours
            + self.Sleep_Hours_Per_Night
        )
        if total > 24:
            raise ValueError("Study, screen time, physical activity, and sleep cannot total more than 24 hours per day.")
        return self

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.options("/{full_path:path}")
def options_handler(full_path: str):
    return {}


model = joblib.load("Mental_Health_Model.pkl")

@app.get("/")
def home():
    return {"message": "Welcome to the mental health prediction API"}

import pandas as pd

@app.post("/predict")
def predict(data: PredictionRequest):
    try:
        df = pd.DataFrame([data.model_dump()])
        prediction = model.predict(df)
        raw_score = float(prediction[0])

        # Risk Heuristic Penalty Adjustments for Extreme Factors
        penalty = 0.0

        # Sleep deprivation penalty
        if data.Sleep_Hours_Per_Night < 4.0:
            penalty += (4.0 - data.Sleep_Hours_Per_Night) * 1.2
        elif data.Sleep_Hours_Per_Night < 6.0:
            penalty += 0.8

        # Screen time overuse penalty
        if data.Avg_Daily_Usage_Hours > 8.0:
            penalty += (data.Avg_Daily_Usage_Hours - 8.0) * 0.35

        # Extreme phone unlock frequency penalty
        if data.Daily_Unlocks > 150:
            penalty += min(2.5, (data.Daily_Unlocks - 150) / 100 * 0.4)

        # Inactivity penalty
        if data.Physical_Activity_Hours == 0 and data.Avg_Daily_Usage_Hours > 6.0:
            penalty += 1.0

        # Self-reported stress weight
        if data.Stress_Level == "High":
            penalty += 1.0
        elif data.Stress_Level == "Very High":
            penalty += 2.0

        # Calculate final clamped score
        final_score = max(0.0, min(10.0, round(raw_score + penalty, 2)))

        if final_score >= 7.5:
            risk_level = "Critical Mental Health Risk"
        elif final_score >= 5.5:
            risk_level = "High Stress / Risk"
        elif final_score >= 3.5:
            risk_level = "Moderate Stress / Risk"
        else:
            risk_level = "Low Stress / Healthy Balance"

        return {
            "prediction": final_score,
            "risk_level": risk_level
        }

    except Exception as e:
        return {
            "error": str(e)
        }

