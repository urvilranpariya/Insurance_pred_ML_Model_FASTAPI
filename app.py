from fastapi import FastAPI
from pydantic import BaseModel, Field, computed_field
from fastapi.responses import JSONResponse
from typing import List, Tuple, Dict, Literal, Annotated
import pickle
import pandas as pd



with open('model.pkl', 'rb') as f:
    model = pickle.load(f)

app = FastAPI()

tier_1_cities = ["Ahemdabad", "Mumbai", "Delhi", "Bangalore", "Chennai", "Kolkata", "Hyderabad", "Pune"]
tier_2_cities = [
    "Jaipur", "Chandigarh", "Indore", "Lucknow", "Patna", "Ranchi", "Visakhapatnam", "Coimbatore",
    "Bhopal", "Nagpur", "Vadodara", "Surat", "Rajkot", "Jodhpur", "Raipur", "Amritsar", "Varanasi",
    "Agra", "Dehradun", "Mysore", "Jabalpur", "Guwahati", "Thiruvananthapuram", "Ludhiana", "Nashik",
    "Allahabad", "Udaipur", "Aurangabad", "Hubli", "Belgaum", "Salem", "Vijayawada", "Tiruchirappalli",
    "Bhavnagar", "Gwalior", "Dhanbad", "Bareilly", "Aligarh", "Gaya", "Kozhikode", "Warangal",
    "Kolhapur", "Bilaspur", "Jalandhar", "Noida", "Guntur", "Asansol", "Siliguri"]


class user_rules(BaseModel):
    age:Annotated[int, Field(..., description='Age Of User', gt=0, lt=100)]
    weight: Annotated[float, Field(..., description='Weight Of User', gt=0)]
    height: Annotated[float, Field(..., description='Height Of User', gt=0)]
    income_in_lpa: Annotated[float, Field(..., description='Annual Income Of User', gt=0)]
    smoker: Annotated[bool, Field(..., description='Are You Smokker?')]
    city: Annotated[str, Field(..., description='Where Are You Belongs', max_length=25)]
    occupation: Annotated[Literal['retired', 'freelancer', 'student', 'government_job',
       'business_owner', 'unemployed', 'private_job'], Field(..., description='Occupation of the user')]
    

    @computed_field
    @property
    def bmi(self) ->float:
        return self.weight/(self.height**2)
    
    @computed_field
    @property
    def lifestyle_risk(self) -> str:
        if self.bmi > 30  and self.smoker:
            return "high"
        elif self.bmi > 25 and self.smoker:
            return "medium"
        else:
            return "low"
        
    @computed_field
    @property
    def city_tier(self) -> int:
        if self.city in tier_1_cities:
            return 1
        elif self.city in tier_2_cities:
            return 2
        else: 
            return 3
        
    @computed_field
    @property
    def age_group(self) -> str:
        if self.age < 25:
            return 'young'
        elif self.age < 45:
            return 'adult'
        elif self.age < 60:
            return 'middle aged'
        else:
            return 'senior'
        
@app.get('/')
def home():
    return {'message': 'Insurance Premium Prediction API'}
        
@app.post('/predict')
def predict_Insurance_premium(data_rule:user_rules):

    input_df = pd.DataFrame([{
    'bmi': data_rule.bmi,
    'age_group': data_rule.age_group,
    'lifestyle_risk': data_rule.lifestyle_risk,
    'city_tier': data_rule.city_tier,
    'income_lpa': data_rule.income_in_lpa,
    'occupation': data_rule.occupation
    }])
    prediction = model.predict(input_df)[0]

    return JSONResponse(status_code=200, content={'Your Category Is ': prediction })


        
