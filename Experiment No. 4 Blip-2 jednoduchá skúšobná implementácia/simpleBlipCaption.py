import torch
from transformers import Blip2Processor, Blip2ForConditionalGeneration
from PIL import Image

# Load the model and processor
processor = Blip2Processor.from_pretrained("Salesforce/blip2-opt-2.7b")
model = Blip2ForConditionalGeneration.from_pretrained(
    "Salesforce/blip2-opt-2.7b", torch_dtype=torch.float16
)
model.to("cuda" if torch.cuda.is_available() else "cpu")

# Load an image (replace with your image path)
image_path = "chart.png"  # Ensure this image exists in your working directory
image = Image.open(image_path)

# Generate a caption
inputs = processor(images=image, return_tensors="pt").to("cuda", torch.float16)
output = model.generate(**inputs)
caption = processor.batch_decode(output, skip_special_tokens=True)[0]

print("Generated Caption:", caption)
