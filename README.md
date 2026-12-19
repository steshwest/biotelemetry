Biotelemetry & Telemedicine Web Application
![Python](https://shields.io)
![FastAPI](https://shields.io)
![Docker](https://shields.io)


A local-network telemedicine and biotelemetry system developed across progressive lab stages, featuring bidirectional audio/video consultation, real-time facial tracking, speech-to-text transcription, and local AI-powered personal data (PII) redaction.

**System Architecture**

![System Architecture](biotelemetry2/architecture.PNG)


**Key Capabilities (biotelemetry2 & telemed_app)**

- Room & Session Management (server.py): FastAPI signaling/coordination server that pairs two user_IDs into a shared consultation session (room_ID).
- Bidirectional Video & Face Tracking (video_server.py): Streams real-time video between both participants while running local computer-vision face detection (blaze_face_short_range.tflite), drawing a green bounding-box overlay for both parties.
- Bidirectional Audio & Privacy-Preserving Transcription (audio_server.py): Streams two-way audio, transcribes speech in real time using Whisper, and passes transcripts through a local Ollama (phi3) LLM agent to automatically filter out sensitive personal identifiable information (names, locations, phone numbers).

**Repository Structure**

This repository captures the chronological progression across three development stages:
1. biotelemetry/ — Client-Server Chatbot (Lab 1)
	- Early client prototype built to connect to an instructor-hosted central server for text-based telemetry and messaging.
2. biotelemetry2/ — Full Local Telemedicine Media & AI Prototype (Lab 2)
	- Complete multi-service local media application featuring separate signaling, audio, and video servers, dual client scripts, face tracking (blaze_face_short_range.tflite), Whisper STT, and Ollama phi3 PII filtering.
3. telemed_app/ — Dockerized Web Application (Latest Stage)
	- Containerized web interface and backend configuration built to run over a local network using Docker Compose.

**How to Run biotelemetry2 (Windows Step-by-Step Sequence)**


**Prerequisites**

- Python 3.10+ with dependencies installed (pip install -r requirements.txt).
- Ollama installed and running locally with the phi3 model pulled (ollama pull phi3).

**Startup Sequence**

Because the signaling, video, audio, and client modules run as coordinated local services, launch them in the following order across separate terminal windows:
1. Start the Signaling / Room Server:

```bash
uvicorn server:app --reload
```

**Use code with caution.**
- (Check the terminal output for the active local port, e.g., http://127.0.0.1:8000.)
2. Create a Consultation Room (room_ID):
	- Open a new browser tab (Incognito recommended to avoid cached sessions) and navigate to http://localhost:<PORT>/docs (e.g., http://localhost:8000/docs).
	- Use the interactive API endpoint to register/enter two user_IDs and generate a shared room_ID. Copy this room_ID.
3. Start the Video Server:
	- Open a new Command Prompt (cmd) window in biotelemetry2/ and run:

```bash
python video_server.py
```

**Use code with caution.**
- When prompted, authorize the session using the room_ID generated in Step 2.
4. Start the Audio & AI Transcription Server:
	- Open another Command Prompt (cmd) window in biotelemetry2/ and run:
    
```bash
python audio_server.py
```

**Use code with caution.**
- Authorize the session using the same room_ID. (Ensure Ollama with phi3 is active in the background for PII filtering.)
5. Launch Participant Client(s):
	- Open one or two additional terminal windows and launch the client script(s) (e.g., python client_1.py / python client_2.py).
	- Enter the shared room_ID and one of the two user_IDs registered in Step 2 to join the call.

**How to Run telemed_app (Docker Version)**

The latest containerized web version lives in telemed_app/.
1. Navigate to the telemed_app folder:

```bash
cd telemed_app
```

**Use code with caution.**
2. Build and launch the containers:

```bash
docker-compose up --build
```

**Use code with caution.**
3. Open your browser and visit http://localhost:<PORT> (check docker-compose.yml or terminal logs for the mapped port).