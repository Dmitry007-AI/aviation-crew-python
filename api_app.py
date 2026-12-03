from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="Crew Optimization API")

class FlightData(BaseModel):
    flight_hours: float
    passengers: int

@app.post("/calculate-crew")
def calculate_crew(data: FlightData):
    pilots = 2
    if data.flight_hours > 8:
        pilots += 1
    flight_attendants = max(2, data.passengers // 50)
    
    return {
        "status": "success",
        "required_pilots": pilots,
        "required_flight_attendants": flight_attendants
    }

@app.get("/", response_class=HTMLResponse)
def read_root():
    html_content = """
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Расчет экипажа самолета</title>
        <style>
            body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f7f6; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
            .container { background-color: white; padding: 40px; border-radius: 10px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); width: 100%; max-width: 400px; }
            h1 { color: #2c3e50; text-align: center; margin-bottom: 30px; font-size: 24px; }
            .form-group { margin-bottom: 20px; }
            label { display: block; margin-bottom: 8px; color: #34495e; font-weight: bold; }
            input { width: 100%; padding: 10px; border: 1px solid #bdc3c7; border-radius: 5px; box-sizing: border-box; font-size: 16px; }
            button { width: 100%; padding: 12px; background-color: #3498db; color: white; border: none; border-radius: 5px; font-size: 16px; cursor: pointer; transition: background 0.3s; }
            button:hover { background-color: #2980b9; }
            .result { margin-top: 20px; padding: 15px; background-color: #e8f8f5; border-left: 5px solid #1abc9c; border-radius: 5px; display: none; }
            .result h3 { margin: 0 0 10px 0; color: #16a085; }
            .result p { margin: 5px 0; color: #2c3e50; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>✈️ Калькулятор экипажа</h1>
            <div class="form-group">
                <label for="hours">Длительность полета (часы):</label>
                <input type="number" id="hours" placeholder="Например: 10" required>
            </div>
            <div class="form-group">
                <label for="passengers">Количество пассажиров:</label>
                <input type="number" id="passengers" placeholder="Например: 150" required>
            </div>
            <button onclick="calculate()">Рассчитать экипаж</button>
            
            <div id="result" class="result">
                <h3>Результат расчета:</h3>
                <p><strong>Пилоты:</strong> <span id="res-pilots"></span></p>
                <p><strong>Бортпроводники:</strong> <span id="res-staff"></span></p>
            </div>
        </div>

        <script>
            async function calculate() {
                const hours = document.getElementById('hours').value;
                const passengers = document.getElementById('passengers').value;
                
                if(!hours || !passengers) {
                    alert("Пожалуйста, заполните все поля");
                    return;
                }

                const response = await fetch('/calculate-crew', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ flight_hours: parseFloat(hours), passengers: parseInt(passengers) })
                });
                
                const data = await response.json();
                
                document.getElementById('res-pilots').innerText = data.required_pilots;
                document.getElementById('res-staff').innerText = data.required_flight_attendants;
                document.getElementById('result').style.display = 'block';
            }
        </script>
    </body>
    </html>
    """
    return html_content
