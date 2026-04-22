import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import time
import re

# Base URL and main page URL
base_url = 'https://thepatternsite.com/'
main_page_url = 'https://thepatternsite.com/chartpatterns.html'

# Headers to mimic a browser
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko)'
}

# Directory to save data
output_dir = 'chart_patterns'
os.makedirs(output_dir, exist_ok=True)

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

        # Step 3: Extract explanations
        # Find the main content div (adjust as necessary)
        content_div = pattern_soup.find('div', class_='BlogPages') or pattern_soup.find('div', {'id': 'maincontent'})
        if not content_div:
            content_div = pattern_soup.body  # Fallback to the entire body

        # Remove scripts and styles
        for script_or_style in content_div(['script', 'style']):
            script_or_style.decompose()

        # Get text and clean it
        text = content_div.get_text(separator='\n', strip=True)

        # Optional: Remove navigation and footer texts if necessary using regex
        text = re.sub(r'(?s)See Also.*', '', text)  # Remove everything after 'See Also'
        text = re.sub(r'(?s).*Bulkowski on', 'Bulkowski on', text)  # Keep everything from 'Bulkowski on'

        # Save the explanation text
        explanation_path = os.path.join(pattern_dir, f"{pattern_name}.txt")
        with open(explanation_path, 'w', encoding='utf-8') as text_file:
            text_file.write(text)

        # Step 4: Extract and save images
        # Only download images that are within the content_div
        for img_tag in content_div.find_all('img'):
            img_src = img_tag.get('src')
            if img_src:
                img_url = urljoin(pattern_url, img_src)
                img_response = requests.get(img_url, headers=headers)
                img_response.raise_for_status()
                img_name = os.path.basename(img_src).split('?')[0]  # Remove query parameters
                img_path = os.path.join(pattern_dir, img_name)
                with open(img_path, 'wb') as img_file:
                    img_file.write(img_response.content)

        print(f"Saved data for pattern: {pattern_name}")
        time.sleep(1)  # Be polite and avoid hammering the server
    except Exception as e:
        print(f"Failed to process {pattern_name}: {e}")

print("Scraping completed.")
