import requests
from bs4 import BeautifulSoup
import csv

def parse_rbc():
    url = 'https://www.rbc.ru/'
    
    # Заголовки, чтобы сайт не блокал
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36'
    }

    try:
        # 1. Запуск страницы
        response = requests.get(url, headers=headers)
        response.raise_for_status() # Проверяем на ошибочки
        
        # 2. Создаем объект BeautifulSoup
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 3. Ищем заголовки
        # На РБК новости в ленте обычно имеют класс 'news-feed__item__title'
        # или находятся внутри блоков с определенными селекторами
        news_items = soup.find_all('span', class_='news-feed__item__title')
        
        results = []
        
        for item in news_items:
            # Очищаем текст от лишних пробелов и переносов
            title = item.get_text(strip=True)
            
            # Попробуем найти ссылку. Обычно она находится в родительском теге <a>
            link = ""
            parent_a = item.find_parent('a')
            if parent_a and parent_a.has_attr('href'):
                link = parent_a['href']
            
            if title:
                results.append({
                    'title': title,
                    'link': link
                })

        # 4. Сохраняем в CSV
        save_to_csv(results)
        print(f"Успешно собрано {len(results)} заголовков.")

    except Exception as e:
        print(f"Произошла ошибка: {e}")

def save_to_csv(data):
    filename = 'rbc_news.csv'
    with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=['title', 'link'])
        writer.writeheader()
        writer.writerows(data)
    print(f"Данные сохранены в файл {filename}")

if __name__ == '__main__':
    parse_rbc()