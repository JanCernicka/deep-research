import requests

# URL of the webpage to download
url = 'https://thepatternsite.com/chartpatterns.html'

# Headers to mimic a browser
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36'
}

# Send a GET request with headers
response = requests.get(url, headers=headers)

# Check for errors
if response.status_code == 200:
    # Save the webpage content to a file
    with open('chartpatterns.html', 'w', encoding='utf-8') as file:
        file.write(response.text)
    print("Webpage downloaded successfully as 'chartpatterns.html'")
else:
    print(f"Failed to download webpage. Status code: {response.status_code}")
