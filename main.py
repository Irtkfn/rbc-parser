import requests
from bs4 import BeautifulSoup
import csv
import logging
import time

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

class RBCParser:
    def __init__(self):
        self.url = 'https://www.rbc.ru/'
        # Расширенные заголовки, чтобы сайт верил, что мы — реальный человек
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Cache-Control': 'max-age=0',
        }

    def get_html(self):
        try:
            # Добавляем небольшую задержку, как будто человек открывает страницу
            time.sleep(1)
            response = requests.get(self.url, headers=self.headers, timeout=15)
            logging.info(f"Статус ответа: {response.status_code}")
            
            if response.status_code != 200:
                logging.error(f"Сайт вернул ошибку {response.status_code}")
                return None
                
            return response.text
        except Exception as e:
            logging.error(f"Ошибка запроса: {e}")
            return None

    def parse(self, html):
        soup = BeautifulSoup(html, 'html.parser')
        data = []
        seen_titles = set()

        # Метод 1: Ищем по стандартным классам РБК
        items = soup.find_all(['span', 'div'], class_=['news-feed__item__title', 'main__feed__title', 'news-feed__item'])
        
        # Метод 2: Если метод 1 не сработал, ищем вообще все ссылки с заголовками внутри ленты
        if not items:
            logging.info("Метод 1 не дал результатов, пробуем Метод 2...")
            items = soup.select('a[href] span') # Ищем любые span внутри ссылок

        for item in items:
            title = item.get_text(strip=True)
            
            # Фильтруем слишком короткие фразы (не новости)
            if not title or len(title) < 10 or title in seen_titles:
                continue
            
            # Ищем ссылку
            link = ""
            if item.name == 'a':
                link = item.get('href', '')
            else:
                parent_a = item.find_parent('a')
                if parent_a:
                    link = parent_a.get('href', '')

            if link:
                if link.startswith('/'):
                    link = f"https://www.rbc.ru{link}"
                elif link.startswith('//'):
                    link = f"https:{link}"
                
                seen_titles.add(title)
                data.append({'title': title, 'link': link})

        return data

    def save_to_csv(self, data, filename='rbc_news.csv'):
        if not data:
            logging.warning("Данные не найдены. Возможно, сайт изменил структуру или заблокировал доступ.")
            return

        with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=['title', 'link'])
            writer.writeheader()
            writer.writerows(data)
        logging.info(f"Готово! Сохранено {len(data)} новостей в файл {filename}")

def main():
    parser = RBCParser()
    logging.info("Запуск парсинга...")
    html = parser.get_html()
    if html:
        # Проверка: получили ли мы вообще нормальный HTML
        if "rbc.ru" not in html.lower():
            logging.error("Получена пустая или заблокированная страница.")
            return
            
        news_data = parser.parse(html)
        parser.save_to_csv(news_data)

if __name__ == '__main__':
    main()