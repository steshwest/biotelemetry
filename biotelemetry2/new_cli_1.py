import cv2
import socket
import numpy as np
import threading
from cryptography.fernet import Fernet
import requests
import pyaudio
import time
import traceback

# --- НАСТРОЙКИ ---
SERVER_IP = "127.0.0.1"
VIDEO_SERVER_PORT = 6000
AUDIO_SERVER_PORT = 7000
MY_VIDEO_PORT = 5005 
MY_AUDIO_PORT = 5005 

CHUNK = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 16000

def get_session_key(user_id, room_id):
    url = f"http://{SERVER_IP}:8000/auth/get_token"
    payload = {"user_id": user_id, "room_id": room_id}
    try:
        response = requests.post(url, json=payload)
        if response.status_code == 200:
            return response.json()['session_key'].encode()
    except Exception as e:
        print(f"Ошибка сети: {e}")
    return None

def receive_video(cipher):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind(("0.0.0.0", MY_VIDEO_PORT))
        print(f"✅ Прием видео запущен на {MY_VIDEO_PORT}")
        while True:
            encrypted_packet, _ = sock.recvfrom(65536)
            decrypted_data = cipher.decrypt(encrypted_packet)
            data = np.frombuffer(decrypted_data, dtype=np.uint8)
            frame = cv2.imdecode(data, cv2.IMREAD_COLOR)
            if frame is not None:
                cv2.imshow("REMOTE VIDEO", frame)
                if cv2.waitKey(1) & 0xFF == ord('q'): break
    except Exception as e:
        print(f"❌ Ошибка в receive_video: {e}")
        traceback.print_exc()

def send_video(cipher):
    try:
        cap = cv2.VideoCapture(0)
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        print(f"✅ Отправка видео на {VIDEO_SERVER_PORT}")
        while True:
            ret, frame = cap.read()
            if not ret: break
            frame = cv2.resize(frame, (320, 240))
            _, buffer = cv2.imencode('.jpg', frame, [int(cv2.IMWRITE_JPEG_QUALITY), 50])
            encrypted_buffer = cipher.encrypt(buffer.tobytes())
            if len(encrypted_buffer) < 65535:
                sock.sendto(encrypted_buffer, (SERVER_IP, VIDEO_SERVER_PORT))
            cv2.imshow("MY VIDEO", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'): break
        cap.release()
    except Exception as e:
        print(f"❌ Ошибка в send_video: {e}")
        traceback.print_exc()

def receive_audio(cipher):
    try:
        p = pyaudio.PyAudio()
        stream = p.open(format=FORMAT, channels=CHANNELS, rate=RATE, output=True)
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind(("0.0.0.0", MY_AUDIO_PORT))
        print(f"✅ Прием аудио запущен на {MY_AUDIO_PORT}")
        while True:
            encrypted_packet, _ = sock.recvfrom(65536)
            decrypted_audio = cipher.decrypt(encrypted_packet)
            stream.write(decrypted_audio)
    except Exception as e:
        print(f"❌ Ошибка в receive_audio: {e}")
        traceback.print_exc()

def send_audio(cipher):
    try:
        p = pyaudio.PyAudio()
        stream = p.open(format=FORMAT, channels=CHANNELS, rate=RATE, input=True, frames_per_buffer=CHUNK)
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        print(f"✅ Отправка аудио на {AUDIO_SERVER_PORT}")
        while True:
            data = stream.read(CHUNK, exception_on_overflow=False)
            encrypted_audio = cipher.encrypt(data)
            sock.sendto(encrypted_audio, (SERVER_IP, AUDIO_SERVER_PORT))
    except Exception as e:
        print(f"❌ Ошибка в send_audio: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    u_id = input("Введите ваш ID: ")
    r_id = input("Введите ID комнаты: ")
    
    key = get_session_key(u_id, r_id)
    if key:
        cipher = Fernet(key)
        
        # Запускаем потоки с небольшой задержкой, чтобы избежать конфликтов драйверов
        funcs = [receive_audio, send_audio, receive_video, send_video]
        threads = []
        
        for func in funcs:
            t = threading.Thread(target=func, args=(cipher,))
            t.start()
            threads.append(t)
            time.sleep(0.5) 
        
        print("\n🚀 СИСТЕМА ПОЛНОСТЬЮ ЗАПУЩЕНА")
        print("Нажмите Ctrl+C для выхода.")
        try:
            while True: time.sleep(1)
        except KeyboardInterrupt:
            print("\nОстановка...")
            cv2.destroyAllWindows()
    else:
        print("Доступ запрещен.")