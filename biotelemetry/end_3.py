import socket
import json

# Настройки сети
UDP_IP = "172.20.10.2" # Замените на IP сервера (который узнали через ping)
UDP_PORT = 9000

# Создаем UDP сокет
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.settimeout(5.0) # Таймаут для ожидания ответов

def send_and_receive(data):
    """Вспомогательная функция для отправки JSON и получения ответа"""
    try:
        # Сериализация: dict -> json string -> bytes
        json_bytes = json.dumps(data).encode('utf-8')
        sock.sendto(json_bytes, (UDP_IP, UDP_PORT))
        
        # Получение ответа: bytes -> string -> dict
        data_res, addr = sock.recvfrom(2048)
        return json.loads(data_res.decode('utf-8'))
    except socket.timeout:
        print("Ошибка: Сервер не ответил (таймаут).")
    except Exception as e:
        print(f"Ошибка сети: {e}")
    return None

# ================= ЭТАП 1: РЕГИСТРАЦИЯ =================
my_nick = input("Введите ваш никнейм для регистрации: ")
reg_data = {
    "cmd": "register",
    "nick": my_nick
}

print("Регистрация...")
reg_response = send_and_receive(reg_data)

if reg_response and "token" in reg_response:
    user_token = reg_response["token"]
    print(f"Регистрация успешна! Ваш токен: {user_token}")
else:
    print("Не удалось зарегистрироваться. Проверьте сервер.")
    exit()

# ================= ЭТАП 2: ОБМЕН СООБЩЕНИЯМИ =================
print("\n--- Режим чата запущен ---")
print("Для выхода введите 'exit'")

while True:
    target_nick = input("\nКому отправить сообщение (ник): ")
    if target_nick.lower() == 'exit':
        break
        
    msg_text = input("Введите текст сообщения: ")
    if msg_text.lower() == 'exit':
        break

    # Формируем JSON согласно требованию сервера
    chat_data = {
        "cmd": "send",
        "token": user_token,
        "to": target_nick,
        "text": msg_text
    }

    print("Отправка...")
    res = send_and_receive(chat_data)
    
    if res:
        print(f"Ответ сервера: {res}")
    else:
        print("Сообщение не отправлено.")

print("Завершение работы.")
