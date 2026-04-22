import cv2
import pytesseract
import re
from PIL import Image
from famous_companies import famous_companies
import numpy as np
from fuzzywuzzy import fuzz
from fuzzywuzzy import process
import easyocr

# Function to preprocess image
def preprocess_image(image_path):
    img = cv2.imread(image_path)
    
    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Resize image to improve OCR accuracy
    gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR)
    
    # Apply GaussianBlur to reduce noise
    blurred = cv2.GaussianBlur(gray, (3, 3), 0)
    
    # Use adaptive thresholding to binarize the image
    adaptive_thresh = cv2.adaptiveThreshold(
        blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
    
    # Use Otsu's binarization
    _, otsu_thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    # Combine the thresholded images to get better results
    processed_img = cv2.bitwise_or(adaptive_thresh, otsu_thresh)
    
    # Apply Canny edge detection
    edges = cv2.Canny(processed_img, 100, 200)
    
    # Apply morphological operations to enhance edges
    kernel = np.ones((3, 3), np.uint8)
    processed_img = cv2.dilate(edges, kernel, iterations=1)
    
    # Save the preprocessed image to inspect it if needed
    cv2.imwrite("preprocessed_image.jpg", processed_img)
    
    return processed_img

# Function to extract text using Tesseract
def extract_text(image_path):
    # Preprocess the image
    processed_image = preprocess_image(image_path)
    
    # Use Tesseract to extract text from the preprocessed image with custom configuration
    config = '--psm 6 --oem 3'
    extracted_text = pytesseract.image_to_string(processed_image, config=config)
    
    return extracted_text

# Function to extract text from specific regions of the image
def extract_text_from_region(image, region):
    x, y, w, h = region
    cropped_image = image[y:y+h, x:x+w]
    config = '--psm 6 --oem 3'
    extracted_text = pytesseract.image_to_string(cropped_image, config=config)
    return extracted_text

# Function to match text with company names using a predefined list first, then regex
def match_company(extracted_text):
    # Tokenize extracted text and use fuzzy matching to find the best match
    best_match, highest_score = None, 0
    for company in famous_companies:
        score = fuzz.partial_ratio(company.lower(), extracted_text.lower())
        if score > highest_score:
            best_match, highest_score = company, score
    
    # If a good match is found, return it
    if highest_score > 80:
        return best_match
    
    # Regex for common company patterns (e.g., "Company Inc.", "Company (Ticker)")
    company_pattern = r'([A-Za-z\s]+(?:Inc\.|Corp\.|Ltd\.|LLC|PLC|\([A-Z]+\)))'
    
    # Try to match using the regex pattern if no match from the list
    regex_match = re.findall(company_pattern, extracted_text)
    
    # If regex found a match, return it; otherwise, return unknown
    return regex_match[0] if regex_match else "Unknown Company"

# Function to extract dates using regex
def extract_dates_from_regions(image):
    height, width = image.shape[:2]
    
    # Define regions for start and end dates
    start_region = (0, int(height * 0.75), int(width * 0.25), int(height * 0.25))  # Bottom-left quarter
    end_region = (int(width * 0.75), int(height * 0.75), int(width * 0.25), int(height * 0.25))  # Bottom-right quarter
    
    # Extract text from the defined regions
    start_text = extract_text_from_region(image, start_region)
    end_text = extract_text_from_region(image, end_region)
    
    # More flexible regex pattern for dates
    date_pattern = r'\b(20[0-9]{2})\b|\b([A-Za-z]{3} \d{1,2},? \d{4})\b|\b(\d{2}/\d{2}/\d{4})\b|\b(\d{4}-\d{2}-\d{2})\b'
    
    # Find date matches in start and end regions
    start_date_match = re.findall(date_pattern, start_text)
    end_date_match = re.findall(date_pattern, end_text)
    
    # Clean the matches and format properly
    start_date = start_date_match[0][0] if start_date_match else "Unknown Start Date"
    end_date = end_date_match[0][0] if end_date_match else "Unknown End Date"
    
    return start_date, end_date

# Main function to analyze stock chart
def analyze_stock_chart(image_path):
    # Step 1: Preprocess the image
    processed_image = preprocess_image(image_path)
    
    # Step 2: Extract text from the entire image for company name matching
    extracted_text = pytesseract.image_to_string(processed_image, config='--psm 6 --oem 3')
    
    # Step 3: Match company name from the extracted text using predefined list first, then regex
    company_name = match_company(extracted_text)
    
    # Step 4: Extract dates from specific regions of the image
    start_date, end_date = extract_dates_from_regions(processed_image)
    
    # Output the results
    print(f"Extracted Company: {company_name}")
    print(f"Extracted Start Date: {start_date}")
    print(f"Extracted End Date: {end_date}")

# Example usage
image_path = "apple stock chart.png"  # Replace with your image
analyze_stock_chart(image_path)