# Экспертная система анализа логов и ошибок в микросервисах
# Лабораторная работа №4

# Таблица переходов (словарь)
# (текущее_состояние, ответ_пользователя) -> (новое_состояние)
# Если ответ = 999, значит это конец и нужно вывести рекомендацию
transitions = {
    # Уровень лога
    (0, "INFO"): (1, 999),
    (0, "WARNING"): (2, 999),
    (0, "ERROR"): (3, 0),
    (0, "FATAL"): (4, 0),
    
    # Коды ошибок для ERROR
    (3, "404"): (6, 0),
    (3, "404 NOT FOUND"): (6, 0),
    (3, "500"): (8, 999),
    (3, "500 INTERNAL"): (8, 999),
    (3, "503"): (7, 0),
    (3, "503 TIMEOUT"): (7, 0),
    (3, "SQL"): (9, 0),
    (3, "SQL DEADLOCK"): (9, 0),
    (3, "NULLPOINTER"): (10, 0),
    (3, "AUTH"): (11, 0),
    (3, "AUTH 401"): (11, 0),
    
    # Коды ошибок для FATAL
    (4, "500"): (5, 999),
    (4, "SQL"): (5, 999),
    
    # Сервисы для 404
    (6, "GATEWAY"): (12, 999),
    (6, "PAYMENT"): (13, 999),
    (6, "NOTIFICATION"): (14, 999),
    
    # Сервисы для 503
    (7, "GATEWAY"): (12, 999),
    (7, "PAYMENT"): (13, 999),
    (7, "NOTIFICATION"): (14, 999),
    
    # Сервисы для SQL
    (9, "PAYMENT"): (15, 999),
    (9, "ORDER"): (16, 999),
    
    # Сервисы для NULLPOINTER
    (10, "AUTH"): (17, 999),
    (10, "ORDER"): (18, 999),
    
    # Уровень для AUTH
    (11, "ERROR"): (19, 999),
    (11, "FATAL"): (20, 999),
}

# Рекомендации (что выводим в конце)
recommendations = {
    1: "Нет ошибки, простое наблюдение",
    2: "Низкий приоритет, наблюдение, анализ в конце дня",
    5: "FATAL - сервис недоступен, немедленное вмешательство (DevOps)",
    8: "500 - проверить конфигурацию сервера, перезапустить сервис (DevOps)",
    12: "Network ошибка - Gateway: проверить маршрутизацию (DevOps)",
    13: "Network ошибка - Payment: проверить платежный шлюз (DevOps)",
    14: "Network ошибка - Notification: проверить SMTP/Push (DevOps)",
    15: "DB ошибка - Payment: проверить БД транзакций (DBA)",
    16: "DB ошибка - Order: проверить БД заказов (DBA)",
    17: "Logic ошибка - Auth: проверить валидацию данных (Backend)",
    18: "Logic ошибка - Order: проверить данные заказа (Backend)",
    19: "Security ошибка - проверить JWT и права доступа (Backend)",
    20: "FATAL Security - НЕМЕДЛЕННО проверить аутентификацию (Security)",
}

# Функция для вывода подсказки
def help_message(state, history):
    print("\n" + "="*50)
    print("ПОМОЩЬ:")
    if state == 0:
        print("Уровни лога:")
        print("  INFO - просто информация, ошибки нет")
        print("  WARNING - предупреждение, не критично")
        print("  ERROR - ошибка, нужен анализ")
        print("  FATAL - серьезная ошибка, сервис упал")
    elif state == 3:
        print("Коды ошибок:")
        print("  404 - ресурс не найден")
        print("  500 - внутренняя ошибка сервера")
        print("  503 - сервис недоступен")
        print("  SQL - проблема с базой данных")
        print("  NULLPOINTER - ошибка в коде")
        print("  AUTH - проблема с доступом")
    elif state in [6, 7]:
        print("Сервисы:")
        print("  GATEWAY - шлюз (маршрутизация)")
        print("  PAYMENT - платежи")
        print("  NOTIFICATION - уведомления")
    elif state == 9:
        print("Сервисы БД:")
        print("  PAYMENT - платежи")
        print("  ORDER - заказы")
    elif state == 10:
        print("Сервисы с ошибкой в логике:")
        print("  AUTH - авторизация")
        print("  ORDER - заказы")
    elif state == 11:
        print("Уровень критичности:")
        print("  ERROR - ошибка")
        print("  FATAL - критическая проблема")
    else:
        if history:
            print("Ваши ответы:")
            for i, a in enumerate(history, 1):
                print(f"  {i}. {a}")
    print("="*50)

# ========== ГЛАВНАЯ ПРОГРАММА ==========

print("="*60)
print("  ЭКСПЕРТНАЯ СИСТЕМА")
print("  АНАЛИЗ ЛОГОВ ОШИБОК В МИКРОСЕРВИСАХ")
print("="*60)
print("\nВводите ответы словами (например: ERROR, 404, GATEWAY)")
print("Доступные команды: help - подсказка, 0 - заново, exit - выход\n")

while True:
    # Начинаем с состояния 0
    state = 0
    history = []
    
    print("="*40)
    print("НОВЫЙ ЛОГ")
    print("="*40)
    
    while True:
        # Состояние 0: вопрос про уровень лога
        if state == 0:
            print("\nВопрос: Какой уровень лога?")
            print("  Варианты: INFO, WARNING, ERROR, FATAL")
            ans = input("> ").strip().upper()
            
            if ans == "HELP":
                help_message(state, history)
                continue
            elif ans == "0":
                break
            elif ans == "EXIT":
                print("До свидания!")
                exit()
            
            key = (state, ans)
            if key in transitions:
                state, end_flag = transitions[key]
                if ans in ["INFO", "WARNING"]:
                    history.append(ans)
                else:
                    history.append(ans)
                if end_flag == 999:
                    print("\n" + "="*60)
                    print("РЕКОМЕНДАЦИЯ:", recommendations[state])
                    print("="*60)
                    break
            else:
                print("Не понял, попробуйте еще раз. Варианты: INFO, WARNING, ERROR, FATAL")
        
        # Состояние 3: вопрос про код ошибки
        elif state == 3:
            print("\nВопрос: Какой код или тип ошибки?")
            print("  Варианты: 404, 500, 503, SQL, NULLPOINTER, AUTH")
            ans = input("> ").strip().upper()
            
            if ans == "HELP":
                help_message(state, history)
                continue
            elif ans == "0":
                break
            elif ans == "EXIT":
                print("До свидания!")
                exit()
            
            # Ищем переход
            found = False
            for (s, a), (new_state, end) in transitions.items():
                if s == state and ans in a:
                    state = new_state
                    history.append(ans)
                    if end == 999:
                        print("\n" + "="*60)
                        print("РЕКОМЕНДАЦИЯ:", recommendations[state])
                        print("="*60)
                        found = True
                        break
                    found = True
                    break
            if not found:
                print("Не понял. Варианты: 404, 500, 503, SQL, NULLPOINTER, AUTH")
        
        # Состояние 4: вопрос про код ошибки для FATAL
        elif state == 4:
            print("\nВопрос: Какой код ошибки? (FATAL)")
            print("  Варианты: 500, SQL")
            ans = input("> ").strip().upper()
            
            if ans == "HELP":
                help_message(state, history)
                continue
            elif ans == "0":
                break
            elif ans == "EXIT":
                print("До свидания!")
                exit()
            
            key = (state, ans)
            if key in transitions:
                state, end_flag = transitions[key]
                history.append(ans)
                print("\n" + "="*60)
                print("РЕКОМЕНДАЦИЯ:", recommendations[state])
                print("="*60)
                break
            else:
                print("Не понял. Варианты: 500, SQL")
        
        # Состояние 6: выбор сервиса для 404
        elif state == 6:
            print("\nВопрос: Какой сервис выдал 404?")
            print("  Варианты: GATEWAY, PAYMENT, NOTIFICATION")
            ans = input("> ").strip().upper()
            
            if ans == "HELP":
                help_message(state, history)
                continue
            elif ans == "0":
                break
            elif ans == "EXIT":
                print("До свидания!")
                exit()
            
            key = (state, ans)
            if key in transitions:
                state, end_flag = transitions[key]
                history.append(ans)
                print("\n" + "="*60)
                print("РЕКОМЕНДАЦИЯ:", recommendations[state])
                print("="*60)
                break
            else:
                print("Не понял. Варианты: GATEWAY, PAYMENT, NOTIFICATION")
        
        # Состояние 7: выбор сервиса для 503
        elif state == 7:
            print("\nВопрос: Какой сервис выдал 503?")
            print("  Варианты: GATEWAY, PAYMENT, NOTIFICATION")
            ans = input("> ").strip().upper()
            
            if ans == "HELP":
                help_message(state, history)
                continue
            elif ans == "0":
                break
            elif ans == "EXIT":
                print("До свидания!")
                exit()
            
            key = (state, ans)
            if key in transitions:
                state, end_flag = transitions[key]
                history.append(ans)
                print("\n" + "="*60)
                print("РЕКОМЕНДАЦИЯ:", recommendations[state])
                print("="*60)
                break
            else:
                print("Не понял. Варианты: GATEWAY, PAYMENT, NOTIFICATION")
        
        # Состояние 9: выбор сервиса для SQL
        elif state == 9:
            print("\nВопрос: Какой сервис связан с БД?")
            print("  Варианты: PAYMENT, ORDER")
            ans = input("> ").strip().upper()
            
            if ans == "HELP":
                help_message(state, history)
                continue
            elif ans == "0":
                break
            elif ans == "EXIT":
                print("До свидания!")
                exit()
            
            key = (state, ans)
            if key in transitions:
                state, end_flag = transitions[key]
                history.append(ans)
                print("\n" + "="*60)
                print("РЕКОМЕНДАЦИЯ:", recommendations[state])
                print("="*60)
                break
            else:
                print("Не понял. Варианты: PAYMENT, ORDER")
        
        # Состояние 10: выбор сервиса для NULLPOINTER
        elif state == 10:
            print("\nВопрос: Какой сервис выдал NULLPOINTER?")
            print("  Варианты: AUTH, ORDER")
            ans = input("> ").strip().upper()
            
            if ans == "HELP":
                help_message(state, history)
                continue
            elif ans == "0":
                break
            elif ans == "EXIT":
                print("До свидания!")
                exit()
            
            key = (state, ans)
            if key in transitions:
                state, end_flag = transitions[key]
                history.append(ans)
                print("\n" + "="*60)
                print("РЕКОМЕНДАЦИЯ:", recommendations[state])
                print("="*60)
                break
            else:
                print("Не понял. Варианты: AUTH, ORDER")
        
        # Состояние 11: выбор уровня для AUTH
        elif state == 11:
            print("\nВопрос: Какой уровень критичности?")
            print("  Варианты: ERROR, FATAL")
            ans = input("> ").strip().upper()
            
            if ans == "HELP":
                help_message(state, history)
                continue
            elif ans == "0":
                break
            elif ans == "EXIT":
                print("До свидания!")
                exit()
            
            key = (state, ans)
            if key in transitions:
                state, end_flag = transitions[key]
                history.append(ans)
                print("\n" + "="*60)
                print("РЕКОМЕНДАЦИЯ:", recommendations[state])
                print("="*60)
                break
            else:
                print("Не понял. Варианты: ERROR, FATAL")
    
    # Вывод истории
    if history:
        print("\nХОД РАССУЖДЕНИЙ:")
        for i, a in enumerate(history, 1):
            print(f"  {i}. {a}")
    
    # Спрашиваем, продолжать или нет
    print("\n" + "-"*40)
    cont = input("Анализировать еще один лог? (да/нет): ").strip().lower()
    if cont not in ["да", "д", "yes", "y"]:
        print("\nСпасибо за использование!")
        break