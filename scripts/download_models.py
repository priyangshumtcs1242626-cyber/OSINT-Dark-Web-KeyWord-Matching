"""
Download and setup NLP models
"""

import sys
from pathlib import Path
import os

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from transformers import AutoTokenizer, AutoModelForSequenceClassification
from backend.config import settings
from backend.utils.logger import setup_logger

logger = setup_logger(__name__)


def download_models():
    """Download pretrained NLP models"""
    try:
        model_path = Path(settings.NLP_MODEL_PATH)
        model_path.mkdir(parents=True, exist_ok=True)
        
        logger.info("Downloading NLP models...")
        
        # For now, use a general BERT model
        # In production, fine-tune on dark web cybercrime corpus
        model_name = "bert-base-uncased"
        
        if settings.NLP_MODEL_TYPE == "roberta":
            model_name = "roberta-base"
        elif settings.NLP_MODEL_TYPE == "distilbert":
            model_name = "distilbert-base-uncased"
        
        logger.info(f"Downloading {model_name}...")
        
        # Download tokenizer
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        tokenizer.save_pretrained(str(model_path))
        logger.info(f"Tokenizer saved to {model_path}")
        
        # Download model if a backend (PyTorch/TF/Flax) is available.
        # AutoModelForSequenceClassification requires one of these libraries.
        backend_available = False
        try:
            import torch  # noqa: F401
            backend_available = True
        except Exception:
            try:
                import tensorflow as tf  # noqa: F401
                backend_available = True
            except Exception:
                try:
                    import flax  # noqa: F401
                    backend_available = True
                except Exception:
                    backend_available = False

        if backend_available:
            model = AutoModelForSequenceClassification.from_pretrained(
                model_name,
                num_labels=10  # Number of threat types
            )
            model.save_pretrained(str(model_path))
            logger.info(f"Model saved to {model_path}")
        else:
            logger.warning(
                "No supported ML backend (torch/tensorflow/flax) found; "
                "skipping model weights download. Tokenizer/config only."
            )
        
        # Export to ONNX if requested
        if settings.NLP_ONNX_RUNTIME:
            try:
                import torch

                logger.info("Converting model to ONNX format...")
                
                dummy_input = tokenizer("test", return_tensors="pt", padding="max_length", max_length=512)
                onnx_path = model_path / "model.onnx"
                
                torch.onnx.export(
                    model,
                    (dummy_input["input_ids"], dummy_input["attention_mask"]),
                    str(onnx_path),
                    input_names=["input_ids", "attention_mask"],
                    output_names=["logits"],
                    dynamic_axes={
                        "input_ids": {0: "batch_size"},
                        "attention_mask": {0: "batch_size"},
                        "logits": {0: "batch_size"}
                    },
                    opset_version=14
                )
                
                logger.info(f"ONNX model saved to {onnx_path}")
                
            except Exception as e:
                logger.warning(f"Failed to convert to ONNX: {e}")
        
        logger.info("Model download completed successfully")
        logger.info(f"\n{'='*60}\n")
        logger.info("NOTE: For production use, fine-tune these models on a")
        logger.info("dark web cybercrime corpus for better accuracy.")
        logger.info(f"{'='*60}\n")
        
        return True
        
    except Exception as e:
        logger.error(f"Model download failed: {e}", exc_info=True)
        return False


if __name__ == "__main__":
    success = download_models()
    sys.exit(0 if success else 1)
