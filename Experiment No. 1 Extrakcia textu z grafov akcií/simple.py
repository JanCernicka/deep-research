import cv2
import pytesseract
import re

# Function to preprocess image
def preprocess_image(image_path):
    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY_INV)
    return thresh

# Function to extract text using OCR
def extract_text(image):
    return pytesseract.image_to_string(image)

# Function to extract dates and company name using regex
def extract_info_from_text(text):
    # Flexible date pattern to capture multiple formats (YYYY-MM-DD, MM/YYYY, YYYY)
    date_pattern = r'(\b\d{4}[-/]\d{2}[-/]\d{2}\b|\b\d{2}/\d{4}\b|\b\d{4}\b)'
    
    # Flexible company pattern to capture "Inc.", "Corp.", "Ltd." or just stock tickers
    company_pattern = r'([A-Za-z]+(?: Inc\.| Corp\.| Ltd\.|\b)|\([A-Z]+\))'
    
    # Find all dates
    dates = re.findall(date_pattern, text)
    
    # Extract company name or stock symbol
    company = re.search(company_pattern, text)

    # Clean up the dates and company information
    if company:
        company_name = company.group(0)
    else:
        company_name = "Unknown Company or Symbol"

    if dates:
        start_date = dates[0]
        end_date = dates[-1]
    else:
        start_date = end_date = "Unknown Date"

    return start_date, end_date, company_name

# Main function
def analyze_graph(image_path):
    processed_image = preprocess_image(image_path)
    extracted_text = extract_text(processed_image)
    start_date, end_date, company_name = extract_info_from_text(extracted_text)
    return start_date, end_date, company_name

# Example usage
image_path = "xyz stock chart.jpg"  # Replace with the path to your image
start_date, end_date, company_name = analyze_graph(image_path)

print(f"Company: {company_name}")
print(f"Start Date: {start_date}")
print(f"End Date: {end_date}")
