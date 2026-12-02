def calculate_crew(flight_hours, passengers):
    """
    Функция для расчета оптимального состава экипажа.
    """
    if flight_hours <= 0 or passengers <= 0:
        return "Ошибка: введены некорректные данные."

    # Логика расчета пилотов (минимум 2, если полет дольше 8 часов - добавляем еще)
    pilots = 2
    if flight_hours > 8:
        pilots += 1
        
    # Логика расчета бортпроводников (1 на каждые 50 пассажиров, но не менее 2)
    flight_attendants = max(2, passengers // 50)
    
    return f"Оптимальный состав экипажа: {pilots} пилота(ов) и {flight_attendants} бортпроводника(ов)."

def main():
    print("--- Система расчета состава экипажа ---")
    try:
        hours = float(input("Введите длительность полета (в часах): "))
        pax = int(input("Введите количество пассажиров: "))
        
        result = calculate_crew(hours, pax)
        print(result)
    except ValueError:
        print("Ошибка: пожалуйста, вводите только числа.")

if __name__ == "__main__":
    main()