import requests
from bs4 import BeautifulSoup

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
}

base_url = 'https://thepatternsite.com/'

def get_links():

    html_text = requests.get(base_url + 'chartpatterns.html', headers=headers).text
    soup = BeautifulSoup(html_text, 'lxml')

    first_column = soup.find('div', class_ = 'column')
    first_column_list_items = first_column.find_all('li')

    first_column_links = []
    for item in first_column_list_items:
        if item.a['href'] not in first_column_links:
            first_column_links.append(item.a['href'])

    return first_column_links


