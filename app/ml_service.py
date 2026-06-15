from transformers import pipeline
import os
import logging

logger = logging.getLogger(__name__)

class MLService:
    def __init__(self):
        self.model_name = os.getenv("MODEL_NAME", "facebook/bart-large-cnn")
        self.model = None
        self.load_model()
    
    def load_model(self):
        try:
            logger.info(f"Loading model: {self.model_name}")
            self.model = pipeline(
                "summarization",
                model=self.model_name,
                device=-1
            )
            logger.info("Model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load model: {str(e)}")
            raise Exception(f"Model loading error: {str(e)}")
    
    def summarize(self, text: str) -> str:
        try:
            if not text or len(text.strip()) == 0:
                raise ValueError("Empty text provided")
            
            max_length = min(len(text.split()), 150)
            min_length = min(30, max_length // 2)
            
            result = self.model(
                text,
                max_length=max_length,
                min_length=min_length,
                do_sample=False
            )
            
            return result[0]['summary_text']
        except Exception as e:
            logger.error(f"Summarization error: {str(e)}")
            raise Exception(f"Summarization failed: {str(e)}")

ml_service = MLService()
