import os
import json
import random

# Root folder containing pattern subfolders
dataset_folder = "charts_and_explanations"

# List to store image-text pairs
dataset = []

# Loop through each pattern folder
for pattern in os.listdir(dataset_folder):
    pattern_folder = os.path.join(dataset_folder, pattern)

    # Ensure it's a directory
    if os.path.isdir(pattern_folder):
        image_path = os.path.join(pattern_folder, "chart.png")
        text_path = os.path.join(pattern_folder, "explanation.txt")

        # Read text explanation
        if os.path.exists(image_path) and os.path.exists(text_path):
            with open(text_path, "r", encoding="utf-8") as file:
                explanation = file.read().strip()  # Remove extra spaces

            # Add to dataset
            dataset.append({
                "image": image_path,
                "text": explanation
            })

# Shuffle dataset
random.shuffle(dataset)

# Select one sample for testing (unseen during training)
test_sample = dataset.pop()  # Remove one random example for testing

# Save training dataset
with open("candlestick_train.json", "w", encoding="utf-8") as train_file:
    json.dump(dataset, train_file, indent=4)

# Save testing dataset (only one example)
with open("candlestick_test.json", "w", encoding="utf-8") as test_file:
    json.dump([test_sample], test_file, indent=4)

print(f"Training dataset saved as candlestick_train.json with {len(dataset)} entries.")
print(f"Test sample saved as candlestick_test.json: {test_sample}")
