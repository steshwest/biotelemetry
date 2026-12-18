from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from typing import Dict, List
import uvicorn

app = FastAPI()

# Словарь, где ключ — ID комнаты, а значение — список подключенных WebSocket-соединений
# { "room123": [ws_doctor, ws_patient] }
rooms: Dict[str, List[WebSocket]] = {}

@app.websocket("/ws/{room_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: str):
    await websocket.accept()
    
    # Если комнаты еще нет в словаре, создаем её
    if room_id not in rooms:
        rooms[room_id] = []
    
    # Проверка: в комнате не может быть больше 2 человек
    if len(rooms[room_id]) >= 2:
        await websocket.send_text("ROOM_FULL")
        await websocket.close()
        return

    rooms[room_id].append(websocket)
    print(f"Пользователь зашел в комнату {room_id}. Всего в комнате: {len(rooms[room_id])}")

    try:
        while True:
            # Ждем сообщение от клиента (это будет технический сигнал WebRTC: Offer, Answer или ICE candidate)
            data = await websocket.receive_text()
            
            # Пересылаем это сообщение всем остальным в этой же комнате
            for client in rooms[room_id]:
                if client != websocket:
                    await client.send_text(data)
    except WebSocketDisconnect:
        # Когда пользователь закрывает вкладку, удаляем его из списка комнаты
        rooms[room_id].remove(websocket)
        print(f"Пользователь покинул комнату {room_id}")

if __name__ == "__main__":
    # Запуск сервера на порту 8000
    uvicorn.run(app, host="0.0.0.0", port=8000)