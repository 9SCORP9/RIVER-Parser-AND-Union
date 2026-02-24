import requests
from bs4 import BeautifulSoup
import os
from urllib.parse import urljoin, urlparse


def download_files_from_div(url, div_id="content"):
    #html страница
    response=requests.get(url, verify=True)

    headers={}

    #сессия
    session=requests.Session()
    #для cookies
    response=session.get(url, headers=headers, timeout=15, verify=False)

    soup=BeautifulSoup(response.text, 'html.parser')

    links = [a['href'] for a in soup.select('p a[href]')]

    print(f"Найдено {len(links)} ссылок")
    print(links)

    #скачивание файлов
    for href in links:
        absolute_url=urljoin(url, href)

        try:
            file_response=requests.get(absolute_url, stream=True)
            file_response.raise_for_status()

            filename=os.path.basename(urlparse(absolute_url).path)

            file_path=os.path.join("files", filename)

            with open(file_path, 'wb') as f:
                for chunk in file_response.iter_content(chunk_size=8192):
                    f.write(chunk)

            print(f"Скачан: {filename}")

        except Exception as e:
            print(f"Ошибка при скачивании {absolute_url}: {e}")


#использование
regbook_link = ""
with open('regbook_link.txt', 'r') as file:
    regbook_link = file.read()
download_files_from_div(regbook_link, "content")


