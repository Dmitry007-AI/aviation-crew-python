import requests
import pandas as pd
from datetime import datetime

def get_habr_vacancies(text):
    print(f"Начинаем поиск вакансий на Хабр Карьере по запросу: '{text}'...")
    
    url = "https://career.habr.com/api/frontend/vacancies"
    
    params = {
        'q': text,
        'type': 'all'
    }
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'application/json'
    }
    
    response = requests.get(url, params=params, headers=headers)
    
    if response.status_code != 200:
        print(f"Ошибка при запросе: {response.status_code}")
        return None

    data = response.json()
    vacancies_list = []
    
    # В API Хабр Карьеры вакансии лежат в ключе 'list'
    for item in data.get('list', []):
        salary_from = item.get('salary', {}).get('from')
        salary_to = item.get('salary', {}).get('to')
        currency = item.get('salary', {}).get('currency')
        
        vacancy = {
            'Название': item.get('title'),
            'Компания': item.get('company', {}).get('title'),
            'Город': item.get('cities', [{}])[0].get('title') if item.get('cities') else 'Не указан',
            'Зарплата от': salary_from,
            'Зарплата до': salary_to,
            'Валюта': currency,
            'Ссылка': f"https://career.habr.com{item.get('href')}"
        }
        vacancies_list.append(vacancy)
        
    return vacancies_list

if __name__ == "__main__":
    search_query = "Python"
    vacancies = get_habr_vacancies(search_query)
    
    if vacancies:
        df = pd.DataFrame(vacancies)
        filename = f"habr_vacancies_{datetime.now().strftime('%Y-%m-%d')}.xlsx"
        df.to_excel(filename, index=False)
        
        print(f"\nУспешно собрано {len(vacancies)} вакансий!")
        print(f"Данные сохранены в файл: {filename}")
        
        # Выведем пару примеров для проверки
        print("\nПримеры найденных вакансий:")
        for v in vacancies[:3]:
            print(f"- {v['Название']} в {v['Компания']}")
    else:
        print("Не удалось собрать данные.")