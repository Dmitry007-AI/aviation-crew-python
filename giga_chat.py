import requests
import json
import uuid
import urllib3

# Отключаем предупреждения о безопасности (нужно для работы с API Сбера)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ТВОЙ КЛЮЧ (Вставь сюда свой Authorization Key из Сбер Студии)
CLIENT_SECRET = "ВСТАВЬ_СЮДА_СВОЙ_КЛЮЧ"

# 1. Получаем Access Token (ключ доступа на 30 минут)
def get_access_token():
    url = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
    payload = 'scope=GIGACHAT_API_PERS'
    headers = {
        'Content-Type': 'application/x-www-form-urlencoded',
        'Accept': 'application/json',
        'RqUID': str(uuid.uuid4()),
        'Authorization': f'Basic {CLIENT_SECRET}'
    }
    
    response = requests.post(url, headers=headers, data=payload, verify=False)
    
    if response.status_code == 200:
        return response.json()['access_token']
    else:
        print(f"Ошибка получения токена: {response.status_code} - {response.text}")
        return None

# 2. Отправляем запрос к нейросети
def ask_gigachat(prompt, token):
    url = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"
    headers = {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
        'Authorization': f'Bearer {token}'
    }
    payload = json.dumps({
        "model": "GigaChat",
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7
    })
    
    response = requests.post(url, headers=headers, data=payload, verify=False)
    
    if response.status_code == 200:
        return response.json()['choices'][0]['message']['content']
    else:
        return f"Ошибка генерации: {response.status_code}"

# --- Запуск ---
if __name__ == "__main__":
    print("Подключаемся к GigaChat...")
    token = get_access_token()
    
    if token:
        print("✅ Успешно подключено!")
        while True:
            question = input("\nВаш вопрос (для выхода напишите 'выход'): ")
            if question.lower() in ['выход', 'exit', 'quit']:
                break
            
            print("GigaChat думает...")
            answer = ask_gigachat(question, token)
            print(f"\n🤖 Ответ: {answer}")
