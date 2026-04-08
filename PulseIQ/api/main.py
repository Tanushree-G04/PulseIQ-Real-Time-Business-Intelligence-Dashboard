from fastapi import FastAPI
from pydantic import BaseModel
import joblib

app = FastAPI()

# Load model
model = joblib.load("../models/churn_model.pkl")

# Input schema
class CustomerData(BaseModel):
    Recency: float
    Frequency: float
    Monetary: float
    Cluster: float

# Home route
@app.get("/")
def home():
    return {"message": "PulseIQ API is running"}

# Health check
@app.get("/health")
def health():
    return {"status": "API is healthy"}

# Prediction
@app.post("/predict")
def predict(data: CustomerData):
    try:
        input_data = [[
            data.Recency,
            data.Frequency,
            data.Monetary,
            data.Cluster
        ]]
        
        prediction = model.predict(input_data)[0]
        
        return {
            "prediction": "Churn" if prediction == 1 else "Not Churn"
        }
    
    except Exception as e:
        return {"error": str(e)}