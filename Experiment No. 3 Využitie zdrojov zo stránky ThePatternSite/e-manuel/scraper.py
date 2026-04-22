import os
import requests
from bs4 import BeautifulSoup
from links import headers, base_url

def create_folder_name(name):
    name = name.replace(' ', '_')
    return "".join(c if c.isalnum() or c in "_-" else "_" for c in name)

def scrape_page(link, path):
    try:
        
        html = requests.get(link, headers = headers).text
        soup = BeautifulSoup(html, 'lxml')

        paragraphs = soup.find_all('p')

        for p in paragraphs:

            img_tag = p.find('img')

            if img_tag:

                next_p = p.find_next_sibling('p')

                if next_p:

                    if 'above' in next_p.text:

                        folder_name = create_folder_name(img_tag.get('alt'))
                        os.makedirs(path + '/' + folder_name, exist_ok = True)
                        img_data = requests.get(base_url + img_tag.get('src'), headers = headers).content

                        with open(path + '/' + folder_name + '/chart.png', 'wb') as img_file:
                            img_file.write(img_data)
                        
                        explanation = ""
                        while next_p and next_p.name == 'p':
                            explanation = explanation + str(next_p.text)
                            next_p = next_p.find_next_sibling()
                        
                        with open(path + '/' + folder_name + '/explanation.txt', 'w', encoding = 'utf-8') as txt_file:
                            txt_file.write(explanation)
    except Exception as e:
        print(e)