import http.client
import json
import threading
import time
import sys

# Настройки сервера
HOST = "172.20.10.2"
PORT = 8000

user_token = None

def make_request(endpoint, data):
    """Вспомогательная функция для отправки POST-запросов через http.client"""
    try:
        # Создаем соединение с сервером
        conn = http.client.HTTPConnection(HOST, PORT, timeout=10)
        
        # Превращаем словарь в JSON-строку и затем в байты
        json_data = json.dumps(data).encode('utf-8')
        
        # Отправляем POST-запрос
        headers = {'Content-Type': 'application/json'}
        conn.request("POST", endpoint, body=json_data, headers=headers)
        
        # Получаем ответ
        response = conn.getresponse()
        res_data = response.read().decode('utf-8')
        
        conn.close()
        
        if response.status == 200:
            return json.loads(res_data)
        else:
            print(f"Ошибка сервера: {response.status}: {res_data}")
            return None
    except Exception as e:
        print(f"Ошибка сети: {e}")
        return None

def receive_messages():
    """Фоновый поток для опроса /inbox"""
    global user_token
    while True:
        if user_token:
            # Вызываем нашу функцию для запроса к /inbox
            res = make_request("/inbox", {"token": user_token})
            if res and isinstance(res, list):
                for msg in res:
                    sys.stdout.write(f"\r\x1b[K[Новое сообщение] {msg.get('from')}: {msg.get('text')}\n")
                    sys.stdout.write("Кому отправить (ник): ")
                    sys.stdout.flush()
        time.sleep(2)

# ================= ЭТАП 1: РЕГИСТРАЦИЯ =================
my_nick = input("Введите ваш никнейм: ")
reg_data = {"cmd": "register", "nick": my_nick}

print("Регистрация...")
reg_res = make_request("/register", reg_data)

if reg_res and "token" in reg_res:
    user_token = reg_res["token"]
    print(f"Успешно! Ваш токен: {user_token}")
else:
    print("Не удалось зарегистрироваться.")
    sys.exit()

# ================= ЭТАП 2: ЗАПУСК ПРИЕМА =================
receiver_thread = threading.Thread(target=receive_messages, daemon=True)
receiver_thread.start()

# ================= ЭТАП 3: ОТПРАВКА =================
print("\n--- Режим HTTP-чата (http.client) запущен ---")
while True:
    target_nick = input("\nКому отправить (ник): ")
    if target_nick.lower() == 'exit': break
        
    msg_text = input("Введите текст: ")
    if msg_text.lower() == 'exit': break

    send_data = {
        "cmd": "send",
        "token": user_token,
        "to": target_nick,
        "text": msg_text
    }

    res = make_request("/send", send_data)
    if res:
        print("Сообщение отправлено!")

print("Завершение работы.")
