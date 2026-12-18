import requests
import threading
import time
import sys

# Настройки сервера (замените IP на адрес вашего сервера)
BASE_URL = "http://172.20.10.2" 

# Глобальная переменная для хранения токена
user_token = None

def receive_messages():
    """
    Фоновый поток для получения сообщений.
    Так как HTTP не позволяет серверу писать первым, мы используем Polling (опрос).
    """
    global user_token
    while True:
        if user_token:
            try:
                # POST /inbox - запрашиваем новые сообщения
                # Передаем токен в теле JSON, чтобы сервер идентифицировал нас
                response = requests.post(f"{BASE_URL}/inbox", json={"token": user_token}, timeout=5)
                
                if response.status_code == 200:
                    messages = response.json()
                    # Если сервер прислал список сообщений
                    if isinstance(messages, list) and len(messages) > 0:
                        for msg in messages:
                            # Используем \r для очистки строки ввода, как в UDP версии
                            sys.stdout.write(f"\r\x1b[K[Новое сообщение] {msg.get('from')}: {msg.get('text')}\n")
                            sys.stdout.write("Кому отправить (ник): ")
                            sys.stdout.flush()
            except Exception:
                # В фоновом потоке ошибки связи лучше подавлять, 
                # чтобы не забивать консоль при временном падении сервера
                pass
        
        # Пауза между опросами сервера (важно, чтобы не забанили за спам)
        time.sleep(2)

# ================= ЭТАП 1: РЕГИСТРАЦИЯ =================
my_nick = input("Введите ваш никнейм: ")
reg_payload = {
    "cmd": "register", 
    "nick": my_nick
}

try:
    print("Регистрация...")
    response = requests.post(f"{BASE_URL}/register", json=reg_payload, timeout=10)
    
    if response.status_code == 200:
        user_token = response.json().get("token")
        print(f"Успешно! Ваш токен: {user_token}")
    else:
        print(f"Ошибка регистрации. Код сервера: {response.status_code}")
        sys.exit()
except Exception as e:
    print(f"Не удалось подключиться к серверу: {e}")
    sys.exit()

# ================= ЭТАП 2: ЗАПУСК ПРИЕМА =================
# Запускаем поток, который будет каждые 2 секунды проверять /inbox
receiver_thread = threading.Thread(target=receive_messages, daemon=True)
receiver_thread.start()

# ================= ЭТАП 3: ОТПРАВКА =================
print("\n--- Режим HTTP-чата запущен ---")
print("Для выхода введите 'exit'")

while True:
    target_nick = input("\nКому отправить (ник): ")
    if target_nick.lower() == 'exit': 
        break
        
    msg_text = input("Введите текст: ")
    if msg_text.lower() == 'exit': 
        break

    # Формат JSON для отправки сообщения
    send_payload = {
        "cmd": "send",
        "token": user_token,
        "to": target_nick,
        "text": msg_text
    }

    try:
        # POST /send
        res = requests.post(f"{BASE_URL}/send", json=send_payload, timeout=10)
        if res.status_code == 200:
            print("Сообщение отправлено!")
        else:
            print(f"Ошибка отправки. Сервер ответил: {res.status_code}")
    except Exception as e:
        print(f"Ошибка сети: {e}")

print("Завершение работы.")
