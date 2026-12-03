from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse
from pypdf import PdfReader
import requests
import json
import uuid
import urllib3
import io

# Отключаем предупреждения о безопасности
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = FastAPI(title="AI Document Assistant")

# ТВОЙ КЛЮЧ GIGACHAT
CLIENT_SECRET = "ВСТАВЬ_СЮДА_СВОЙ_КЛЮЧ"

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
    return None

def ask_gigachat_with_context(context, question, token):
    url = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"
    headers = {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
        'Authorization': f'Bearer {token}'
    }
    
    # Формируем промпт (инструкцию для ИИ)
    prompt = f"""
    Ты — умный ассистент. Я дам тебе текст из документа. Твоя задача — ответить на вопрос пользователя, используя ТОЛЬКО информацию из этого текста. Если ответа в тексте нет, так и скажи: "В документе нет ответа на этот вопрос".
    
    Текст документа:
    {context[:4000]}  # Берем первые 4000 символов, чтобы не превысить лимит
    
    Вопрос пользователя: {question}
    """
    
    payload = json.dumps({
        "model": "GigaChat",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.1 # Делаем ИИ более точным, менее творческим
    })
    
    response = requests.post(url, headers=headers, data=payload, verify=False)
    
    if response.status_code == 200:
        return response.json()['choices'][0]['message']['content']
    return f"Ошибка ИИ: {response.status_code}"

# --- Веб-интерфейс (HTML) ---
@app.get("/", response_class=HTMLResponse)
def index():
    return """
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <title>AI Ассистент по документам</title>
        <style>
            body { font-family: Arial, sans-serif; background: #f0f2f5; display: flex; justify-content: center; padding-top: 50px; }
            .container { background: white; padding: 30px; border-radius: 10px; box-shadow: 0 4px 10px rgba(0,0,0,0.1); width: 500px; }
            h2 { text-align: center; color: #333; }
            .form-group { margin-bottom: 15px; }
            input[type="file"] { width: 100%; padding: 10px; border: 1px solid #ccc; border-radius: 5px; }
            input[type="text"] { width: 100%; padding: 10px; border: 1px solid #ccc; border-radius: 5px; box-sizing: border-box; margin-top: 10px; }
            button { width: 100%; padding: 12px; background: #28a745; color: white; border: none; border-radius: 5px; cursor: pointer; font-size: 16px; margin-top: 10px; }
            button:hover { background: #218838; }
            #result { margin-top: 20px; padding: 15px; background: #e9ecef; border-radius: 5px; display: none; }
        </style>
    </head>
    <body>
        <div class="container">
            <h2>📄 AI Ассистент по документам</h2>
            <div class="form-group">
                <label>Загрузите PDF документ:</label>
                <input type="file" id="pdfFile" accept=".pdf">
            </div>
            <div class="form-group">
                <input type="text" id="question" placeholder="Задайте вопрос по документу...">
            </div>
            <button onclick="analyze()">Задать вопрос ИИ</button>
            
            <div id="result">
                <strong>Ответ ИИ:</strong>
                <p id="answerText"></p>
            </div>
        </div>

        <script>
            async function analyze() {
                const fileInput = document.getElementById('pdfFile');
                const questionInput = document.getElementById('question');
                const resultDiv = document.getElementById('result');
                const answerText = document.getElementById('answerText');

                if (!fileInput.files[0] || !questionInput.value) {
                    alert("Пожалуйста, выберите файл и введите вопрос.");
                    return;
                }

                const formData = new FormData();
                formData.append('file', fileInput.files[0]);
                formData.append('question', questionInput.value);

                answerText.innerText = "ИИ читает документ и думает...";
                resultDiv.style.display = 'block';

                try {
                    const response = await fetch('/analyze-pdf', {
                        method: 'POST',
                        body: formData
                    });
                    const data = await response.json();
                    answerText.innerText = data.answer;
                } catch (error) {
                    answerText.innerText = "Ошибка при обращении к серверу.";
                }
            }
        </script>
    </body>
    </html>
    """

# --- Обработчик запроса ---
@app.post("/analyze-pdf")
async def analyze_pdf(file: UploadFile = File(...), question: str = Form(...)):
    # 1. Читаем PDF
    pdf_content = await file.read()
    reader = PdfReader(io.BytesIO(pdf_content))
    
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
        
    # 2. Получаем токен
    token = get_access_token()
    if not token:
        return {"answer": "Ошибка авторизации в GigaChat. Проверьте ключ."}
        
    # 3. Спрашиваем ИИ
    answer = ask_gigachat_with_context(text, question, token)
    return {"answer": answer}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8001) # Используем порт 8001, чтобы не конфликтовать с прошлым проектом
