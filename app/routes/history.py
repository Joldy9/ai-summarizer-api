from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy import desc
import logging
from app.models import RequestHistory
from app.schemas import HistoryResponse
from app.database import get_db

router = APIRouter()
logger = logging.getLogger(__name__)

@router.get("/history", response_model=list[HistoryResponse])
async def get_history(db: Session = Depends(get_db)):
    try:
        history = db.query(RequestHistory).order_by(
            desc(RequestHistory.created_at)
        ).limit(20).all()
        
        logger.info(f"Retrieved {len(history)} entries")
        return history
    except Exception as e:
        logger.error(f"Database error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@router.get("/history/{history_id}", response_model=HistoryResponse)
async def get_history_item(history_id: int, db: Session = Depends(get_db)):
    try:
        history_item = db.query(RequestHistory).filter(
            RequestHistory.id == history_id
        ).first()
        
        if not history_item:
            raise HTTPException(status_code=404, detail=f"ID {history_id} not found")
        
        logger.info(f"Retrieved entry {history_id}")
        return history_item
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Database error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
