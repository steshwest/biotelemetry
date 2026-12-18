import socket
import numpy as np
import threading
import requests
import whisper
import ollama
from cryptography.fernet import Fernet
import time
import re

# --- НАСТРОЙКИ ---
MAIN_SERVER_URL = "http://127.0.0.1:8000"
LISTEN_PORT = 7000
FORWARD_PORT = 5005 # Порт второго клиента для аудио
FORWARD_IP = "127.0.0.1"

print("Загрузка Whisper (tiny)...")
stt_model = whisper.load_model("tiny")

class AudioAnalyticsServer:
    def __init__(self):
        self.rooms_keys = {} 
        self.audio_buffer = [] 
        self.buffer_lock = threading.Lock()

    def register_room(self, room_id, user_id):
        try:
            url = f"{MAIN_SERVER_URL}/auth/get_token"
            payload = {"user_id": user_id, "room_id": room_id}
            response = requests.post(url, json=payload)
            if response.status_code == 200:
                key = response.json()['session_key'].encode()
                self.rooms_keys[room_id] = Fernet(key)
                print(f"✅ Ключ аудио-комнаты {room_id} получен!")
                return True
        except Exception as e:
            print(f"❌ Ошибка связи: {e}")
        return False

    def is_meaningful_text(self, text):
        """Проверка: не является ли текст галлюцинацией или шумом"""
        if not text or len(text.strip()) < 3:
            return False
        
        # Если в тексте слишком много не-кириллических и не-латинских символов (например, иероглифы),
        # скорее всего это галлюцинация Whisper на шуме.
        non_alpha_numeric = len(re.findall(r'[^\w\s\d\.,!?]', text))
        if non_alpha_numeric > len(text) * 0.3: 
            return False
            
        return True

    def analyze_speech(self):
        print("🤖 Аналитик речи (версия 2.0) запущен...")
        while True:
            time.sleep(10) 
            
            with self.buffer_lock:
                if not self.audio_buffer:
                    continue
                audio_data = np.concatenate(self.audio_buffer)
                self.audio_buffer = []
            
            try:
                # 1. Конвертация для Whisper
                audio_float32 = audio_data.astype(np.float32) / 32768.0
                
                # 2. Транскрибация с подавлением галлюцинаций
                # Используем language='ru', чтобы Whisper не переключался на китайский/корейский
                result = stt_model.transcribe(audio_float32, fp16=False, language='ru')
                text = result['text'].strip()
                
                # Проверяем, есть ли в тексте смысл
                if not self.is_meaningful_text(text):
                    # print("🔇 Пропущено: шум или пустой фрагмент")
                    continue

                print(f"🎙️ Распознано: {text}")
                
                # 3. Строгая цензура через Ollama
                # Изменяем промпт на максимально директивный
                response = ollama.chat(model='phi3', messages=[
                    {
                        'role': 'system', 
                        'content': (
                            'Ты — автоматический медицинский цензор. Твоя единственная задача: '
                            '1. Заменить все имена, города, телефоны, адреса на [DATA REDACTED]. '
                            '2. Заменить слово "пациент" и любые его формы на "[Подопытный 30821]". '
                            '3. ЗАПРЕЩЕНО добавлять свои комментарии, объяснения, варианты или вводные фразы. '
                            '4. Отвечай ТОЛЬКО исправленным текстом. Если текст не требует правок, верни его как есть.'
                        )
                    },
                    {'role': 'user', 'content': text},
                ])
                
                clean_text = response['message']['content'].strip()
                
                # Дополнительная проверка: если модель начала выдавать промпт или "Course solution", отсекаем это
                if "инструкция" in clean_text.lower() or " solution" in clean_text.lower():
                    continue

                print(f"✨ Очищено: {clean_text}")
                print("-" * 30)
                
            except Exception as e:
                print(f"⚠️ Ошибка анализа: {e}")

    def analyze_speech(self):
        print("🤖 Аналитик речи запущен...")
        while True:
            time.sleep(10) 
            
            with self.buffer_lock:
                if not self.audio_buffer:
                    continue
                audio_data = np.concatenate(self.audio_buffer)
                self.audio_buffer = []
            
            try:
                # --- РЕАЛЬНЫЙ WHISPER ---
                # Конвертируем int16 в float32 и нормализуем (от -1.0 до 1.0)
                audio_float32 = audio_data.astype(np.float32) / 32768.0
                
                print("🎙️ Транскрибация через Whisper...")
                result = stt_model.transcribe(audio_float32, fp16=False)
                text = result['text'].strip()
                
                if not text:
                    continue

                print(f"🧠 Анализ текста через Ollama: {text}")
                response = ollama.chat(model='phi3', messages=[
                    {'role': 'system', 'content': 'Ты — медицинский цензор. Замени все персональные данные (имена, города, телефоны) на [DATA REDACTED]. Замени все упоминания слова пациент и его производных на [Подопытный 30821]. Отвечай только исправленным текстом.'},
                    {'role': 'user', 'content': text},
                ])
                
                clean_text = response['message']['content']
                print(f"📄 Оригинал: {text}")
                print(f"✨ Очищено: {clean_text}")
                
            except Exception as e:
                print(f"⚠️ Ошибка анализа: {e}")

    def process_audio(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind(("0.0.0.0", LISTEN_PORT))
        print(f"🚀 Audio Server запущен на порту {LISTEN_PORT}...")
        
        while True:
            try:
                data, addr = sock.recvfrom(65536)
                if not self.rooms_keys: continue
                cipher = list(self.rooms_keys.values())[0]
                
                # Расшифровка
                decrypted_audio = cipher.decrypt(data)
                
                with self.buffer_lock:
                    self.audio_buffer.append(np.frombuffer(decrypted_audio, dtype=np.int16))
                
                # Пересылка (с защитой от WinError 10054)
                try:
                    encrypted_audio = cipher.encrypt(decrypted_audio)
                    sock.sendto(encrypted_audio, (FORWARD_IP, FORWARD_PORT))
                except socket.error:
                    pass # Игнорируем ошибки отправки, если получатель не слушает
                
            except Exception as e:
                print(f"⚠️ Ошибка аудио-потока: {e}")

if __name__ == "__main__":
    server = AudioAnalyticsServer()
    r_id = input("Введите ID комнаты: ")
    u_id = input("Введите ваш ID: ")
    
    if server.register_room(r_id, u_id):
        t_proxy = threading.Thread(target=server.process_audio, daemon=True)
        t_analyst = threading.Thread(target=server.analyze_speech, daemon=True)
        t_proxy.start()
        t_analyst.start()
        
        try:
            while True: time.sleep(1)
        except KeyboardInterrupt:
            print("Выключение...")