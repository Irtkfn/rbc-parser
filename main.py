import requests
from bs4 import BeautifulSoup
import csv
import logging

# Настройка логирования, чтобы видеть прогресс в консоли
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

class RBCParser:
    def __init__(self):
        self.url = 'https://www.rbc.ru/'
        # User-Agent нужен, чтобы сайт не принял нас за вредоносного бота
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36'
        }

    def get_html(self):
        """Загружает страницу и возвращает HTML-код"""
        try:
            response = requests.get(self.url, headers=self.headers, timeout=10)
            response.raise_for_status() # Выдаст ошибку, если сайт недоступен
            return response.text
        except requests.RequestException as e:
            logging.error(f"Ошибка при загрузке страницы: {e}")
            return None

    def parse(self, html):
        """Разбирает HTML и извлекает заголовки и ссылки"""
        soup = BeautifulSoup(html, 'html.parser')
        
        # Основной класс заголовков в ленте РБК на данный момент
        news_items = soup.find_all('span', class_='news-feed__item__title')
        
        data = []
        for item in news_items:
            # Текст заголовка
            title = item.get_text(strip=True)
            
            # Поиск ссылки (находится в родительском теге <a>)
            link = ""
            parent_a = item.find_parent('a')
            if parent_a and parent_a.has_attr('href'):
                link = parent_a['href']
                
                # Если ссылка относительная (начинается с /), делаем её полной
                if link.startswith('/'):
                    link = f"https://www.rbc.ru{link}"
                # Бывают ссылки вида //www.rbc.ru/...
                elif link.startswith('//'):
                    link = f"https:{link}"
            
            if title:
                data.append({
                    'title': title,
                    'link': link
                })
        return data

    def save_to_csv(self, data, filename='rbc_news.csv'):
        """Сохраняет список словарей в CSV файл"""
        if not data:
            logging.warning("Данные для сохранения отсутствуют.")
            return

        try:
            # utf-8-sig гарантирует, что Excel в Windows откроет файл без странных символов
            with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.DictWriter(f, fieldnames=['title', 'link'])
                writer.writeheader()
                writer.writerows(data)
            logging.info(f"Успех! Собрано {len(data)} новостей. Файл: {filename}")
        except IOError as e:
            logging.error(f"Ошибка при сохранении файла: {e}")

def main():
    parser = RBCParser()
    logging.info("Запуск парсинга РБК...")
    
    html = parser.get_html()
    if html:
        news_data = parser.parse(html)
        parser.save_to_csv(news_data)
    else:
        logging.error("Не удалось получить содержимое страницы.")

if __name__ == '__main__':
    main()