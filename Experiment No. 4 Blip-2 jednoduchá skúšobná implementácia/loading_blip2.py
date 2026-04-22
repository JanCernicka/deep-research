from transformers import Blip2Processor, Blip2ForConditionalGeneration
import torch
from PIL import Image

# Load the BLIP-2 processor and model
processor = Blip2Processor.from_pretrained("Salesforce/blip2-opt-2.7b")
model = Blip2ForConditionalGeneration.from_pretrained("Salesforce/blip2-opt-2.7b", device_map="auto")

# Load the test image
image = Image.open("Experiment No. 4 Blip-2 jednoduchá skúšobná implementácia/chart.png")

# Define a more specific prompt
prompt = "What does this financial chart show?"

# Process the image and prompt
inputs = processor(images=image, text=prompt, return_tensors="pt").to("cuda", torch.float16)

# Generate text with additional parameters
generated_ids = model.generate(**inputs, max_length=50, num_beams=5, temperature=0.7)
generated_text = processor.batch_decode(generated_ids, skip_special_tokens=True)[0].strip()

print(generated_text)
