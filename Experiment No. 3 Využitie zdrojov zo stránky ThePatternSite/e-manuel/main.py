from links import get_links, base_url, headers
import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

def find_biggest_image(soup, page_url):
    """
    Find the biggest <img> by comparing width*height or falling back to
    Content-Length if width/height attributes are missing.
    Returns (img_url, area).
    """
    images = soup.find_all("img")
    if not images:
        return None, None
    
    biggest_image_url = None
    biggest_area = 0
    
    for img in images:
        src = img.get("src")
        if not src:
            continue
        
        # Build absolute image URL
        img_url = urljoin(page_url, src)

        # Try to parse width & height from HTML attributes
        width = 0
        height = 0
        if img.has_attr("width"):
            try:
                width = int(img["width"])
            except ValueError:
                pass
        if img.has_attr("height"):
            try:
                height = int(img["height"])
            except ValueError:
                pass
        
        area = width * height

        # If area is 0, try to get content length from a HEAD request
        if area == 0:
            try:
                head_resp = requests.head(img_url, headers=headers, timeout=10)
                head_resp.raise_for_status()
                content_length = int(head_resp.headers.get("Content-Length", 0))
                area = content_length
            except:
                area = 0

        # Update largest if we have a bigger area
        if area > biggest_area:
            biggest_area = area
            biggest_image_url = img_url
    
    return biggest_image_url, biggest_area

def extract_text_after_h1_until_h2_see_also(soup):
    """
    Extract text starting after the first <h1> and stop at <h2>See Also</h2>.
    """
    text_chunks = []
    h1_tag = soup.find("h1")
    if not h1_tag:
        return ""

    current = h1_tag.next_sibling  # Start from whatever follows the </h1>

    while current:
        # Stop if this element is <h2> with text "See Also"
        if current.name == "h2" and "See Also" in current.get_text():
            break
        
        # Collect text if it's a Tag or NavigableString
        if hasattr(current, "get_text"):
            chunk = current.get_text(strip=True)
            if chunk:
                text_chunks.append(chunk)
        else:
            # Possibly a NavigableString
            chunk = str(current).strip()
            if chunk:
                text_chunks.append(chunk)
        
        current = current.next_sibling

    # Join everything into a single string
    return "\n".join(text_chunks)

def main():
    links = get_links()
    os.makedirs("subpages", exist_ok=True)

    for i, link in enumerate(links, start=1):
        # Build the full URL from the base + relative link
        full_url = urljoin(base_url, link)
        print(f"Processing link {i}/{len(links)}: {full_url}")

        # Create a sub-directory for each link
        folder_name = os.path.join("subpages", f"subpage_{i}")
        os.makedirs(folder_name, exist_ok=True)

        # Download the page with custom headers
        try:
            response = requests.get(full_url, headers=headers, timeout=15)
            response.raise_for_status()
        except Exception as e:
            print(f"Failed to retrieve {full_url}: {e}")
            continue

        soup = BeautifulSoup(response.text, "html.parser")

        # 1) Extract text from <h1> until <h2>See Also</h2>
        extracted_text = extract_text_after_h1_until_h2_see_also(soup)

        # Save as text.txt
        text_file_path = os.path.join(folder_name, "text.txt")
        with open(text_file_path, "w", encoding="utf-8") as f:
            f.write(extracted_text)

        # 2) Find the biggest image and download it
        img_url, area = find_biggest_image(soup, full_url)
        if img_url:
            try:
                img_resp = requests.get(img_url, headers=headers, timeout=15)
                img_resp.raise_for_status()

                # Force PNG if server says 'png', otherwise .jpg
                content_type = img_resp.headers.get("Content-Type", "").lower()
                if "png" in content_type:
                    extension = ".png"
                else:
                    extension = ".jpg"

                # Save the image
                image_file_path = os.path.join(folder_name, "image" + extension)
                with open(image_file_path, "wb") as img_file:
                    img_file.write(img_resp.content)

            except Exception as e:
                print(f"Failed to download image {img_url}: {e}")
        else:
            print("No valid image found on this page.")

if __name__ == "__main__":
    main()
