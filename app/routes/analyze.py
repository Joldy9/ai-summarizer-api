from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
import logging
from app.schemas import AnalyzeRequest, AnalyzeResponse
from app.models import RequestHistory
from app.database import get_db
from app.ml_service import ml_service

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_text(request: AnalyzeRequest, db: Session = Depends(get_db)):
    try:
        if not request.text or not request.text.strip():
            raise HTTPException(status_code=400, detail="Text cannot be empty")
        
        if len(request.text.strip()) < 10:
            raise HTTPException(status_code=400, detail="Text is too short (minimum 10 characters)")
        
        logger.info(f"Processing text of length: {len(request.text)}")
        
        try:
            summary = ml_service.summarize(request.text)
            score = None
        except Exception as e:
            logger.error(f"Model error: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Model error: {str(e)}")
        
        try:
            history_entry = RequestHistory(
                input_text=request.text,
                result_text=summary,
                model_name=ml_service.model_name
            )
            db.add(history_entry)
            db.commit()
            logger.info(f"Saved with ID: {history_entry.id}")
        except Exception as e:
            logger.error(f"Database error: {str(e)}")
            db.rollback()
            raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
        
        return AnalyzeResponse(result=summary, score=score)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")
