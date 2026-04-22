import cv2
import pytesseract
import re
from PIL import Image
from famous_companies import famous_companies



# Function to preprocess image
def preprocess_image(image_path):
    img = cv2.imread(image_path)
    
    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Apply GaussianBlur to reduce noise
    blurred = cv2.GaussianBlur(gray, (3, 3), 0)
    
    # Use adaptive thresholding to binarize the image
    processed_img = cv2.adaptiveThreshold(
        blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
    
    # Save the preprocessed image to inspect it if needed
    cv2.imwrite("preprocessed_image.jpg", processed_img)
    
    return Image.open("preprocessed_image.jpg")

# Function to extract text using Tesseract
def extract_text(image_path):
    # Preprocess the image
    processed_image = preprocess_image(image_path)
    
    # Use Tesseract to extract text from the preprocessed image
    extracted_text = pytesseract.image_to_string(processed_image)
    
    return extracted_text

# Function to match text with company names using a predefined list first, then regex
def match_company(extracted_text):
    # Check if the text contains a famous company from the predefined list
    for company in famous_companies:
        if company.lower() in extracted_text.lower():
            return company
    
    # Regex for common company patterns (e.g., "Company Inc.", "Company (Ticker)")
    company_pattern = r'([A-Za-z\s]+(?:Inc\.|Corp\.|Ltd\.|\([A-Z]+\)))'
    
    # Try to match using the regex pattern if no match from the list
    regex_match = re.findall(company_pattern, extracted_text)
    
    # If regex found a match, return it; otherwise, return unknown
    return regex_match[0] if regex_match else "Unknown Company"

# Function to extract dates using regex
def extract_dates(extracted_text):
    # More flexible regex pattern for dates
    date_pattern = r'\b(20[0-9]{2})\b|\b([A-Za-z]{3} \'\d{2})\b|\b(20[0-9]{2}-[0-9]{2}-[0-9]{2})\b'
    
    # Find all date matches
    date_matches = re.findall(date_pattern, extracted_text)
    
    # Clean the matches and format properly
    cleaned_dates = [match[0] if match[0] else match[1] for match in date_matches]
    
    if len(cleaned_dates) >= 2:
        start_date = cleaned_dates[0]
        end_date = cleaned_dates[-1]
    elif len(cleaned_dates) == 1:
        start_date = cleaned_dates[0]
        end_date = "Unknown End Date"
    else:
        start_date = "Unknown Start Date"
        end_date = "Unknown End Date"
    
    return start_date, end_date

# Main function to analyze stock chart
def analyze_stock_chart(image_path):
    # Step 1: Extract text from the image
    extracted_text = extract_text(image_path)
    
    # Step 2: Match company name from the extracted text using predefined list first, then regex
    company_name = match_company(extracted_text)
    
    # Step 3: Extract dates from the extracted text
    start_date, end_date = extract_dates(extracted_text)
    
    # Output the results
    print(f"Extracted Company: {company_name}")
    print(f"Extracted Start Date: {start_date}")
    print(f"Extracted End Date: {end_date}")

# Example usage
image_path = "apple stock chart.png"  # Replace with your image
analyze_stock_chart(image_path)
