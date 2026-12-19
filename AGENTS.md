AGENTS.md — Repository Guide for Automated Code Review


**Repository Layout & Evaluation Scope**

This repository contains three progressive lab stages. Evaluate each directory according to its intended scope:
* biotelemetry/ — Archived Lab 1 prototype. Basic client script designed to connect to an external instructor-hosted server (server code is intentionally absent).
* biotelemetry2/ — Primary Lab 2 multi-service prototype. Full bidirectional audio/video telemedicine application with FastAPI signaling (server.py), real-time BlazeFace tracking (video_server.py), Whisper STT, and Ollama phi3 PII redaction (audio_server.py).
* telemed_app/ — Dockerized web prototype. Containerized local-network web wrapper configured via docker-compose.yml.

**Runtime & Environment Constraints**

When inspecting or testing biotelemetry2/, note the following architectural dependencies:
1. Stateful Startup Order: server.py must be started first via uvicorn server:app to register two user_IDs and generate a room_ID via /docs before video_server.py, audio_server.py, and client scripts can authenticate.
2. External Local Services: audio_server.py relies on a locally running Ollama instance with the phi3 model pulled (ollama pull phi3) for PII filtering.
3. Hardware Interfaces: video_server.py and client scripts capture live webcam and microphone streams; headless environments without audio/video devices will not be able to execute end-to-end media loops without mocking.

**Key Commands**

- Install Python dependencies: pip install -r requirements.txt
- Start signaling server (biotelemetry2/): uvicorn server:app --reload
- Start media servers (biotelemetry2/): python video_server.py and python audio_server.py
- Start Dockerized web app (telemed_app/): docker-compose up --build