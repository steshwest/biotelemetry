import socket
import json

# Настройки сети
# UDP_IP = "127.0.0.1" # Замените на IP другого ПК в локальной сети
UDP_IP = "172.20.10.2" # Замените на IP другого ПК в локальной сети
UDP_PORT = 9000

# Создаем UDP сокет
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

while True:
    text = input("Введите сообщение для отправки (или 'exit' для выхода): ")
    if text.lower() == 'exit':
        break
        
    # Данные должны быть в байтах, поэтому используем .encode()
    sock.sendto(text.encode('utf-8'), (UDP_IP, UDP_PORT))
    
    # Ждем ответ от сервера
    try:
        # Устанавливаем таймаут, чтобы программа не зависла, если сервер не ответит
        sock.settimeout(2.0) 
        # data, addr = sock.recvfrom(1024)
        data, addr = sock.recvfrom(65535)
        print(f"Ответ от сервера: {data.decode('utf-8')}")
    except socket.timeout:
        print("Сервер не ответил вовремя.")

print("Завершение работы.")
