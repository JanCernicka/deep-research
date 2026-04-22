import torch
from datasets import Dataset
from transformers import Blip2Processor, Blip2ForConditionalGeneration, Trainer, TrainingArguments, DataCollatorForSeq2Seq
from PIL import Image
import json

torch.cuda.empty_cache()
# Load BLIP-2 model
processor = Blip2Processor.from_pretrained("Salesforce/blip2-flan-t5-xl")
model = Blip2ForConditionalGeneration.from_pretrained(
    "Salesforce/blip2-flan-t5-xl", torch_dtype=torch.float16
).to("cuda" if torch.cuda.is_available() else "cpu")

# Load training dataset
with open("candlestick_train.json", "r") as f:
    train_data = json.load(f)

# Convert dataset into a list of image-text pairs
def load_data(example):
    return {"image": Image.open(example["image"]), "text": example["text"]}

train_dataset = [load_data(item) for item in train_data]

def preprocess(example):
    # Process image and text inputs
    inputs = processor(
        images=example["image"], 
        text=example["text"], 
        return_tensors="pt", 
        padding="max_length", 
        truncation=True, 
        max_length=128
    )

    # Tokenize text to create labels for loss calculation
    labels = processor.tokenizer(
        example["text"], 
        return_tensors="pt", 
        padding="max_length", 
        truncation=True, 
        max_length=128
    )["input_ids"]

    labels[labels == processor.tokenizer.pad_token_id] = -100  # Mask padding for loss calculation

    inputs["labels"] = labels  # Attach labels for training
    return {k: v.squeeze() for k, v in inputs.items()}

train_dataset = Dataset.from_list([preprocess(d) for d in train_dataset])

data_collator = DataCollatorForSeq2Seq(processor.tokenizer, model=model, padding=True)

# Training setup
training_args = TrainingArguments(
    output_dir="./blip2-candlestick",
    per_device_train_batch_size=1,  # Reduce batch size
    num_train_epochs=3,
    save_steps=500,
    save_total_limit=2,
    logging_dir="./logs",
    logging_steps=100,
    fp16=True  
)

# Fine-tune BLIP-2
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    data_collator=data_collator, 
)

trainer.train()

# Save fine-tuned model
model.save_pretrained("./blip2-candlestick")
processor.save_pretrained("./blip2-candlestick")

print("Fine-tuning complete!")
