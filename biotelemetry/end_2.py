import socket
import json

# Настройки сети
UDP_IP = "172.20.10.2" # Замените на IP сервера (который узнали через ping)
UDP_PORT = 9000

# Создаем UDP сокет
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

print("Клиент запущен. Для выхода введите 'exit'")

while True:
    text = input("Введите сообщение: ")
    if text.lower() == 'exit':
        break
    
    # 1. Создаем данные в виде словаря (структура JSON)
    reg_data_to_send = {
        "cmd": "register",
        "nick": text
    }

    msg_data_to_send = {
        "cmd": "send",
        "token": text,
        "status": "active"
    }
    
    # 2. Превращаем словарь в JSON-строку
    json_string = json.dumps(data_to_send)
    
    # 3. Кодируем строку в байты и отправляем
    sock.sendto(json_string.encode('utf-8'), (UDP_IP, UDP_PORT))
    
    # Ожидание ответа от сервера
    try:
        sock.settimeout(2.0) 
        data, addr = sock.recvfrom(1024)
        # Сервер тоже может прислать JSON, тогда его нужно декодировать:
        response = json.loads(data.decode('utf-8'))
        print(f"Ответ от сервера: {response}")
    except socket.timeout:
        print("Сервер не ответил вовремя.")
    except json.JSONDecodeError:
        print(f"Сервер прислал не JSON: {data.decode('utf-8')}")

print("Завершение работы.")
