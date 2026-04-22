import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import re
import time

# Base URL and main page URL
base_url = 'https://thepatternsite.com/'
main_page_url = 'https://thepatternsite.com/chartpatterns.html'

# Headers to mimic a browser
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
}

# Directory to save data
output_dir = 'chart_patterns'
os.makedirs(output_dir, exist_ok=True)

# List of images to ignore
ignore_images = {'smile.gif', 'Top.jpg', 'Up3f.JPG', 'UpArrow.JPG', 'EOCP2e.jpg'}

# Step 1: Fetch and parse the main page to extract links
response = requests.get(main_page_url, headers=headers)
response.raise_for_status()
soup = BeautifulSoup(response.text, 'html.parser')

# Extract all links to pattern pages
pattern_links = []
for ul in soup.find_all('ul'):
    for li in ul.find_all('li'):
        a_tag = li.find('a', href=True)
        if a_tag:
            href = a_tag['href']
            if href.endswith('.html') and 'chartpatterns.html' not in href:
                pattern_url = urljoin(base_url, href)
                pattern_links.append(pattern_url)

# Remove duplicates
pattern_links = list(set(pattern_links))

# Step 2: Process each pattern page
for idx, pattern_url in enumerate(pattern_links):
    pattern_name = pattern_url.split('/')[-1].split('.')[0]
    print(f"Processing pattern: {pattern_name} ({pattern_url})")
    
    try:
        # Fetch the pattern page
        response = requests.get(pattern_url, headers=headers)
        response.raise_for_status()
        pattern_soup = BeautifulSoup(response.text, 'html.parser')

        # Create a folder for this pattern
        pattern_dir = os.path.join(output_dir, pattern_name)
        os.makedirs(pattern_dir, exist_ok=True)

        # Find all images to process
        all_images = pattern_soup.find_all('img')
        processed_images = []
        image_counter = 0

        for img_tag in all_images:
            img_src = img_tag.get('src')
            if not img_src:
                continue
            img_filename = os.path.basename(img_src).split('?')[0]
            if img_filename in ignore_images:
                continue

            # Build the full image URL
            img_url = urljoin(pattern_url, img_src)

            # Determine the context of the image
            parent = img_tag.parent

            # Initialize variables
            explanation_text = ''
            image_saved = False

            # Case 1: Image within a slideshow
            slide_div = img_tag.find_parent('div', class_='mySlides')
            if slide_div:
                # Extract text within the same 'mySlides' div
                text_elements = slide_div.find_all(['p', 'div'], recursive=False)
                explanations = []
                for elem in text_elements:
                    if elem != img_tag:
                        explanations.append(elem.get_text(separator='\n', strip=True))
                explanation_text = '\n'.join(explanations)
                # Save the image and explanation
                image_counter += 1
                subfolder = os.path.join(pattern_dir, f"{pattern_name}_{image_counter}")
                os.makedirs(subfolder, exist_ok=True)
                # Download image
                img_response = requests.get(img_url, headers=headers)
                img_response.raise_for_status()
                img_path = os.path.join(subfolder, img_filename)
                with open(img_path, 'wb') as img_file:
                    img_file.write(img_response.content)
                # Save explanation
                explanation_path = os.path.join(subfolder, f"{pattern_name}_{image_counter}.txt")
                with open(explanation_path, 'w', encoding='utf-8') as text_file:
                    text_file.write(explanation_text)
                image_saved = True

            # Case 2: Image within a paragraph
            elif parent.name == 'p':
                # Collect following siblings until a boundary
                explanations = []
                next_sibling = parent.find_next_sibling()
                while next_sibling and next_sibling.name in ['p', 'div']:
                    # Stop if we reach a new section
                    if next_sibling.name in ['h2', 'h3']:
                        break
                    explanations.append(next_sibling.get_text(separator='\n', strip=True))
                    next_sibling = next_sibling.find_next_sibling()
                explanation_text = '\n'.join(explanations)
                # Save the image and explanation
                image_counter += 1
                subfolder = os.path.join(pattern_dir, f"{pattern_name}_{image_counter}")
                os.makedirs(subfolder, exist_ok=True)
                # Download image
                img_response = requests.get(img_url, headers=headers)
                img_response.raise_for_status()
                img_path = os.path.join(subfolder, img_filename)
                with open(img_path, 'wb') as img_file:
                    img_file.write(img_response.content)
                # Save explanation
                explanation_path = os.path.join(subfolder, f"{pattern_name}_{image_counter}.txt")
                with open(explanation_path, 'w', encoding='utf-8') as text_file:
                    text_file.write(explanation_text)
                image_saved = True

            # Case 3: Image within a table cell
            elif parent.name == 'td':
                # Get text from adjacent cells
                explanations = []
                td_parent = parent.parent
                if td_parent:
                    cells = td_parent.find_all('td')
                    for cell in cells:
                        if cell != parent:
                            explanations.append(cell.get_text(separator='\n', strip=True))
                explanation_text = '\n'.join(explanations)
                # Save the image and explanation
                image_counter += 1
                subfolder = os.path.join(pattern_dir, f"{pattern_name}_{image_counter}")
                os.makedirs(subfolder, exist_ok=True)
                # Download image
                img_response = requests.get(img_url, headers=headers)
                img_response.raise_for_status()
                img_path = os.path.join(subfolder, img_filename)
                with open(img_path, 'wb') as img_file:
                    img_file.write(img_response.content)
                # Save explanation
                explanation_path = os.path.join(subfolder, f"{pattern_name}_{image_counter}.txt")
                with open(explanation_path, 'w', encoding='utf-8') as text_file:
                    text_file.write(explanation_text)
                image_saved = True

            # Additional cases can be added here as needed

            if image_saved:
                print(f"Saved image and explanation for: {img_filename}")
                processed_images.append(img_filename)

        time.sleep(1)  # Be polite and avoid hammering the server
    except Exception as e:
        print(f"Failed to process {pattern_name}: {e}")

print("Scraping completed.")
