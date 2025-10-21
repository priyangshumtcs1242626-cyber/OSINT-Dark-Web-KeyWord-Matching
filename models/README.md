# NLP Models Directory

This directory stores the downloaded NLP models used for threat classification.

## Directory Structure

```
models/
└── cyberbert/
    ├── config.json           # Model configuration
    ├── pytorch_model.bin     # PyTorch model weights
    ├── model.onnx           # ONNX optimized model (optional)
    ├── tokenizer_config.json
    ├── vocab.txt
    └── special_tokens_map.json
```

## Downloading Models

Run the download script:

```powershell
python scripts/download_models.py
```

This will download BERT-base-uncased by default (~500MB).

## Model Types Supported

Configure in `.env`:

```bash
# Options: bert, roberta, distilbert
NLP_MODEL_TYPE=bert
```

## Fine-Tuning for Dark Web

For production use, fine-tune the model on a dark web cybercrime corpus:

```python
from transformers import AutoModelForSequenceClassification, AutoTokenizer, Trainer, TrainingArguments

# Load base model
model = AutoModelForSequenceClassification.from_pretrained("bert-base-uncased", num_labels=10)
tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")

# Prepare your labeled dark web dataset
# train_dataset = ...

# Training arguments
training_args = TrainingArguments(
    output_dir="./models/cyberbert-finetuned",
    num_train_epochs=3,
    per_device_train_batch_size=8,
    save_steps=500,
    save_total_limit=2,
)

# Train
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
)

trainer.train()
model.save_pretrained("./models/cyberbert-finetuned")
```

## Using ONNX Runtime

For faster inference, enable ONNX:

```bash
NLP_ONNX_RUNTIME=True
```

The download script will automatically export to ONNX format.

## GPU Acceleration

If you have a CUDA-capable GPU:

```bash
NLP_USE_GPU=True
```

This can speed up classification by 10-100x.

## Placeholder

Models will be downloaded here by the setup script.
