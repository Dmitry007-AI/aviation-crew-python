from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import requests
import json
import uuid
import urllib3
import io
from pypdf import PdfReader

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = FastAPI(title="AI Crew Ops - Intergalactic Edition")

# Твой ключ GigaChat (вставь свой)
CLIENT_SECRET = "ВСТАВЬ_СЮДА_СВОЙ_КЛЮЧ"

# --- 1. Логика расчета экипажа (из проекта 1) ---
class FlightData(BaseModel):
    flight_hours: float
    passengers: int

def calculate_crew_logic(hours, pax):
    pilots = 2
    if hours > 8: pilots += 1
    attendants = max(2, pax // 50)
    return pilots, attendants

# --- 2. Логика работы с ИИ (из проекта 5) ---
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
    return response.json().get('access_token') if response.status_code == 200 else None

def ask_ai(context, question, token):
    url = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"
    headers = {'Content-Type': 'application/json', 'Authorization': f'Bearer {token}'}
    prompt = f"Ты — бортовой ИИ. Ответь на вопрос, используя ТОЛЬКО этот текст: {context[:3000]}. Вопрос: {question}"
    payload = json.dumps({"model": "GigaChat", "messages": [{"role": "user", "content": prompt}], "temperature": 0.1})
    response = requests.post(url, headers=headers, data=payload, verify=False)
    return response.json()['choices'][0]['message']['content'] if response.status_code == 200 else "Ошибка ИИ"

# --- 3. Межгалактический Интерфейс (HTML/CSS/JS) ---
@app.get("/", response_class=HTMLResponse)
def index():
    return """
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <title>AI Crew Ops</title>
        <style>
            body { font-family: 'Courier New', monospace; background-color: #0a0a1a; color: #00ffcc; margin: 0; padding: 20px; display: flex; justify-content: center; }
            .container { width: 900px; background: rgba(10, 20, 30, 0.9); border: 1px solid #00ffcc; border-radius: 15px; padding: 30px; box-shadow: 0 0 20px #00ffcc; }
            h1 { text-align: center; text-transform: uppercase; letter-spacing: 3px; border-bottom: 2px solid #00ffcc; padding-bottom: 10px; }
            .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 20px; }
            .panel { border: 1px solid #00ffcc; padding: 20px; border-radius: 10px; }
            h2 { font-size: 18px; color: #ff00ff; margin-top: 0; }
            input[type="number"], input[type="text"] { width: 100%; padding: 10px; margin: 5px 0; background: #111; border: 1px solid #00ffcc; color: #00ffcc; border-radius: 5px; box-sizing: border-box; }
            button { width: 100%; padding: 12px; background: #00ffcc; color: #000; border: none; border-radius: 5px; font-weight: bold; cursor: pointer; margin-top: 10px; text-transform: uppercase; }
            button:hover { background: #ff00ff; color: #fff; box-shadow: 0 0 10px #ff00ff; }
            #crew-result, #ai-result { margin-top: 15px; padding: 10px; background: #000; border-left: 3px solid #ff00ff; display: none; white-space: pre-wrap; }
            input[type="file"] { color: #00ffcc; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🚀 AI CREW OPS 🛸</h1>
            <div class="grid">
                <!-- Панель расчета экипажа -->
                <div class="panel">
                    <h2>1. Расчет Экипажа</h2>
                    <input type="number" id="hours" placeholder="Часы полета (напр. 10)">
                    <input type="number" id="pax" placeholder="Пассажиры (напр. 150)">
                    <button onclick="calcCrew()">Рассчитать</button>
                    <div id="crew-result"></div>
                </div>

                <!-- Панель ИИ-ассистента -->
                <div class="panel">
                    <h2>2. Анализ Документа (ИИ)</h2>
                    <input type="file" id="pdfFile" accept=".pdf">
                    <input type="text" id="question" placeholder="Вопрос по документу">
                    <button onclick="analyzePDF()">Спросить ИИ</button>
                    <div id="ai-result"></div>
                </div>
            </div>
        </div>

        <script>
            async function calcCrew() {
                const hours = document.getElementById('hours').value;
                const pax = document.getElementById('pax').value;
                const resDiv = document.getElementById('crew-result');
                
                if(!hours || !pax) return alert("Введите данные!");
                
                const response = await fetch('/calculate', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({flight_hours: parseFloat(hours), passengers: parseInt(pax)})
                });
                const data = await response.json();
                resDiv.style.display = 'block';
                resDiv.innerHTML = `<strong>Пилоты:</strong> ${data.pilots} <br> <strong>Бортпроводники:</strong> ${data.attendants}`;
            }

            async function analyzePDF() {
                const fileInput = document.getElementById('pdfFile');
                const question = document.getElementById('question').value;
                const resDiv = document.getElementById('ai-result');
                
                if(!fileInput.files[0] || !question) return alert("Выберите файл и введите вопрос!");
                
                const formData = new FormData();
                formData.append('file', fileInput.files[0]);
                formData.append('question', question);
                
                resDiv.style.display = 'block';
                resDiv.innerText = "ИИ сканирует документ...";
                
                const response = await fetch('/analyze', { method: 'POST', body: formData });
                const data = await response.json();
                resDiv.innerText = data.answer;
            }
        </script>
    </body>
    </html>
    """

# --- 4. Эндпоинты для обработки запросов ---
@app.post("/calculate")
def calculate(data: FlightData):
    pilots, attendants = calculate_crew_logic(data.flight_hours, data.passengers)
    return {"pilots": pilots, "attendants": attendants}

@app.post("/analyze")
async def analyze(file: UploadFile = File(...), question: str = Form(...)):
    pdf_content = await file.read()
    reader = PdfReader(io.BytesIO(pdf_content))
    text = "".join([page.extract_text() + "\n" for page in reader.pages])
    
    token = get_access_token()
    if not token: return {"answer": "Ошибка авторизации в GigaChat"}
    
    answer = ask_ai(text, question, token)
    return {"answer": answer}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8002)
