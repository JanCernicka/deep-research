import os
import json
from PIL import Image

# Path to your unzipped dataset
dataset_dir = "charts_and_explanations"
output_file = "preprocessed_dataset.json"

data = []

for folder_name in os.listdir(dataset_dir):
    folder_path = os.path.join(dataset_dir, folder_name)
    if os.path.isdir(folder_path):
        # Load the chart image and explanation text
        chart_path = os.path.join(folder_path, "chart.png")  # Adjust extension if needed
        explanation_path = os.path.join(folder_path, "explanation.txt")

        if os.path.exists(chart_path) and os.path.exists(explanation_path):
            with open(explanation_path, "r") as f:
                explanation = f.read().strip()

            # Add to dataset
            data.append({
                "image": chart_path,
                "text": explanation
            })

# Save the dataset in JSON format
with open(output_file, "w") as f:
    json.dump(data, f, indent=4)

print(f"Dataset saved to {output_file}")
