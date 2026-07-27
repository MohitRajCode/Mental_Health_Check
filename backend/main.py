from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import joblib

from pydantic import BaseModel, Field, model_validator

class PredictionRequest(BaseModel):
    Study_Hours: float = Field(ge=0, le=24)
    Age: int = Field(ge=0, le=100)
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

# The Vite frontend runs on a different local origin (usually port 5173),
# so browsers need this permission before they can call the API on port 8000.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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

        return {
            "prediction": float(prediction[0])
        }

    except Exception as e:
        return {
            "error": str(e)
        }
