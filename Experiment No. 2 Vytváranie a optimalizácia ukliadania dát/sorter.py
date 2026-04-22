import os
import shutil

# Define the base directory for storing data
base_dir = "Stock_Data"
interval_folders = {
    "daily": os.path.join(base_dir, "Daily"),
    "weekly": os.path.join(base_dir, "Weekly"),
    "monthly": os.path.join(base_dir, "Monthly")
}

# Create base directory and interval folders if they don't exist
os.makedirs(base_dir, exist_ok=True)
for folder in interval_folders.values():
    os.makedirs(folder, exist_ok=True)

# Define the directory where your CSV files are currently saved
data_directory = os.getcwd()  # Adjust if files are in a different directory

# Move files to respective interval folders
for filename in os.listdir(data_directory):
    if filename.endswith(".csv"):
        # Determine the interval based on filename
        if "daily" in filename.lower():
            target_folder = interval_folders["daily"]
        elif "weekly" in filename.lower():
            target_folder = interval_folders["weekly"]
        elif "monthly" in filename.lower():
            target_folder = interval_folders["monthly"]
        else:
            # Skip files that don't match any interval
            print(f"Skipping {filename} (unknown interval)")
            continue
        
        # Move file to the target folder
        source_path = os.path.join(data_directory, filename)
        target_path = os.path.join(target_folder, filename)
        
        # Move the file
        shutil.move(source_path, target_path)
        print(f"Moved {filename} to {target_folder}")

print("Files organized into interval-based folders.")