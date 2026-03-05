from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.api_schemas import PredictRequest, PredictResponse
from app.services import prediction_service

router = APIRouter()


@router.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest, db: Session = Depends(get_db)):
    try:
        result = prediction_service.predict_churn(db, req.customer_id)
        return PredictResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
