"""
NLP-based threat classification using transformer models
"""

import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import onnxruntime as ort
import numpy as np
from typing import Dict, Any, List, Tuple
import json

from backend.config import settings
from backend.utils.logger import setup_logger

logger = setup_logger(__name__)


class ThreatClassifier:
    """
    NLP-based threat and sentiment classifier
    """
    
    # Threat type labels
    THREAT_TYPES = [
        'credential_leak',
        'exploit_sale',
        'ransomware',
        'phishing_kit',
        'malware_sale',
        'ddos_service',
        'account_compromise',
        'data_breach',
        'discussion',
        'spam'
    ]
    
    # Threat levels
    THREAT_LEVELS = ['critical', 'high', 'medium', 'low', 'info']
    
    # Sentiment labels
    SENTIMENTS = ['urgent', 'threatening', 'sales_pitch', 'informational', 'benign']
    
    def __init__(self, model_path: str = None, use_onnx: bool = None):
        """
        Initialize classifier
        
        Args:
            model_path: Path to model directory
            use_onnx: Use ONNX runtime for inference
        """
        self.model_path = model_path or settings.NLP_MODEL_PATH
        self.use_onnx = use_onnx if use_onnx is not None else settings.NLP_ONNX_RUNTIME
        self.max_length = settings.NLP_MAX_LENGTH
        self.device = 'cuda' if settings.NLP_USE_GPU and torch.cuda.is_available() else 'cpu'
        
        self.tokenizer = None
        self.model = None
        self.onnx_session = None
        
        self._load_model()
    
    def _load_model(self):
        """Load the model and tokenizer"""
        try:
            logger.info(f"Loading NLP model from {self.model_path}")
            
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.model_path,
                model_max_length=self.max_length
            )
            
            if self.use_onnx:
                # Load ONNX model for faster inference
                onnx_path = f"{self.model_path}/model.onnx"
                self.onnx_session = ort.InferenceSession(
                    onnx_path,
                    providers=['CPUExecutionProvider']
                )
                logger.info("Loaded ONNX model for inference")
            else:
                # Load PyTorch model
                self.model = AutoModelForSequenceClassification.from_pretrained(
                    self.model_path
                )
                self.model.to(self.device)
                self.model.eval()
                logger.info(f"Loaded PyTorch model on {self.device}")
            
        except Exception as e:
            logger.error(f"Failed to load NLP model: {e}")
            logger.warning("NLP classification will use fallback rules")
    
    def classify(self, text: str) -> Dict[str, Any]:
        """
        Classify text for threat type, level, and sentiment
        
        Args:
            text: Text to classify
            
        Returns:
            Classification results dictionary
        """
        if not self.tokenizer:
            return self._fallback_classification(text)
        
        try:
            # Tokenize
            inputs = self.tokenizer(
                text,
                max_length=self.max_length,
                truncation=True,
                padding='max_length',
                return_tensors='pt' if not self.use_onnx else 'np'
            )
            
            # Run inference
            if self.use_onnx:
                outputs = self._onnx_inference(inputs)
            else:
                outputs = self._pytorch_inference(inputs)
            
            # Post-process outputs
            threat_type, threat_type_confidence = self._get_threat_type(outputs)
            threat_level = self._get_threat_level(threat_type, threat_type_confidence)
            sentiment, sentiment_confidence = self._get_sentiment(outputs)
            key_phrases = self._extract_key_phrases(text)
            entities = self._extract_entities(text)
            
            return {
                'threat_type': threat_type,
                'threat_level': threat_level,
                'sentiment': sentiment,
                'confidence_score': float(threat_type_confidence),
                'sentiment_confidence': float(sentiment_confidence),
                'key_phrases': key_phrases,
                'entities': entities,
                'model_version': settings.NLP_MODEL_TYPE
            }
            
        except Exception as e:
            logger.error(f"Classification error: {e}", exc_info=True)
            return self._fallback_classification(text)
    
    def _onnx_inference(self, inputs: Dict) -> np.ndarray:
        """Run ONNX inference"""
        # Convert to numpy if needed (inputs might already be numpy arrays)
        input_ids = inputs['input_ids']
        attention_mask = inputs['attention_mask']
        
        # Check if already numpy array, otherwise convert
        if hasattr(input_ids, 'numpy'):
            input_ids = input_ids.numpy()
        if hasattr(attention_mask, 'numpy'):
            attention_mask = attention_mask.numpy()
        
        onnx_inputs = {
            'input_ids': input_ids,
            'attention_mask': attention_mask
        }
        
        outputs = self.onnx_session.run(None, onnx_inputs)
        return outputs[0]
    
    def _pytorch_inference(self, inputs: Dict) -> torch.Tensor:
        """Run PyTorch inference"""
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        with torch.no_grad():
            outputs = self.model(**inputs)
        
        return outputs.logits.cpu().numpy()
    
    def _get_threat_type(self, logits: np.ndarray) -> Tuple[str, float]:
        """Determine threat type from logits"""
        probabilities = self._softmax(logits[0])
        predicted_idx = np.argmax(probabilities)
        confidence = probabilities[predicted_idx]
        
        if predicted_idx < len(self.THREAT_TYPES):
            threat_type = self.THREAT_TYPES[predicted_idx]
        else:
            threat_type = 'unknown'
        
        return threat_type, confidence
    
    def _get_threat_level(self, threat_type: str, confidence: float) -> str:
        """Determine threat level based on type and confidence"""
        critical_threats = ['ransomware', 'credential_leak', 'data_breach']
        high_threats = ['exploit_sale', 'malware_sale', 'account_compromise']
        medium_threats = ['phishing_kit', 'ddos_service']
        
        if confidence < settings.CLASSIFICATION_CONFIDENCE_THRESHOLD:
            return 'info'
        
        if threat_type in critical_threats:
            return 'critical'
        elif threat_type in high_threats:
            return 'high'
        elif threat_type in medium_threats:
            return 'medium'
        elif threat_type == 'discussion':
            return 'low'
        else:
            return 'info'
    
    def _get_sentiment(self, logits: np.ndarray) -> Tuple[str, float]:
        """Extract sentiment from logits"""
        # Simplified sentiment analysis
        # In production, use a separate sentiment model
        probabilities = self._softmax(logits[0])
        max_prob = np.max(probabilities)
        
        if max_prob > 0.8:
            return 'urgent', max_prob
        elif max_prob > 0.6:
            return 'threatening', max_prob
        elif max_prob > 0.4:
            return 'sales_pitch', max_prob
        else:
            return 'informational', max_prob
    
    def _extract_key_phrases(self, text: str) -> List[str]:
        """Extract important phrases from text"""
        # Simplified keyword extraction
        # In production, use advanced NER or keyword extraction
        
        key_indicators = [
            'password', 'username', 'admin', 'root', 'exploit',
            'vulnerability', 'breach', 'leak', 'database', 'access',
            'credentials', 'ransomware', 'bitcoin', 'payment', 'hack'
        ]
        
        words = text.lower().split()
        found_phrases = []
        
        for indicator in key_indicators:
            if indicator in words:
                # Find context around keyword
                idx = words.index(indicator)
                start = max(0, idx - 2)
                end = min(len(words), idx + 3)
                phrase = ' '.join(words[start:end])
                found_phrases.append(phrase)
        
        return found_phrases[:10]  # Limit to top 10
    
    def _extract_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract named entities (emails, IPs, crypto addresses)"""
        import re
        
        entities = {
            'emails': [],
            'ip_addresses': [],
            'crypto_addresses': [],
            'urls': []
        }
        
        # Email regex
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        entities['emails'] = re.findall(email_pattern, text)
        
        # IP address regex
        ip_pattern = r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
        entities['ip_addresses'] = re.findall(ip_pattern, text)
        
        # Bitcoin address regex (simplified)
        btc_pattern = r'\b[13][a-km-zA-HJ-NP-Z1-9]{25,34}\b'
        entities['crypto_addresses'] = re.findall(btc_pattern, text)
        
        # URL regex
        url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        entities['urls'] = re.findall(url_pattern, text)
        
        return entities
    
    def _fallback_classification(self, text: str) -> Dict[str, Any]:
        """Rule-based fallback classification"""
        text_lower = text.lower()
        
        # Simple keyword-based classification
        if any(word in text_lower for word in ['password', 'credentials', 'login', 'username']):
            threat_type = 'credential_leak'
            threat_level = 'high'
        elif any(word in text_lower for word in ['exploit', 'vulnerability', '0day', 'cve']):
            threat_type = 'exploit_sale'
            threat_level = 'high'
        elif any(word in text_lower for word in ['ransomware', 'encrypt', 'decryption key']):
            threat_type = 'ransomware'
            threat_level = 'critical'
        elif any(word in text_lower for word in ['database', 'dump', 'leak', 'breach']):
            threat_type = 'data_breach'
            threat_level = 'critical'
        else:
            threat_type = 'discussion'
            threat_level = 'info'
        
        return {
            'threat_type': threat_type,
            'threat_level': threat_level,
            'sentiment': 'informational',
            'confidence_score': 0.5,
            'sentiment_confidence': 0.5,
            'key_phrases': self._extract_key_phrases(text),
            'entities': self._extract_entities(text),
            'model_version': 'fallback_rules'
        }
    
    @staticmethod
    def _softmax(x: np.ndarray) -> np.ndarray:
        """Compute softmax values"""
        exp_x = np.exp(x - np.max(x))
        return exp_x / exp_x.sum()


# Global classifier instance
_classifier: ThreatClassifier = None


def get_classifier() -> ThreatClassifier:
    """Get or create global classifier instance"""
    global _classifier
    
    if _classifier is None:
        _classifier = ThreatClassifier()
    
    return _classifier
