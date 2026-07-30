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
        score = max(0.0, min(10.0, round(raw_score, 2)))

        if score >= 6.5:
            risk_level = "High Stress / Mental Risk"
        elif score >= 4.0:
            risk_level = "Moderate Stress / Moderate Risk"
        else:
            risk_level = "Low Stress / Healthy Balance"

        return {
            "prediction": score,
            "risk_level": risk_level
        }

    except Exception as e:
        return {
            "error": str(e)
        }

