# backend/app/main.py (VERSÃO CORRIGIDA PARA WINDOWS ASYNCIO)
from dotenv import load_dotenv
load_dotenv()

import asyncio
import threading
import json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from .sniffer import start_sniffing
from .aggregator import get_and_clear_old_data
from .response_actions import get_new_alerts
from .ips_engine import load_threat_intelligence
# --- INÍCIO DA MUDANÇA ---
# Importamos o módulo response_actions diretamente para podermos chamar uma função dele.
from . import response_actions
# --- FIM DA MUDANÇA ---

app = FastAPI(title="Projeto Apollo - Centro de Controle")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

class ConnectionManager:
    def __init__(self): self.active_connections = []
    async def connect(self, ws): await ws.accept(); self.active_connections.append(ws)
    def disconnect(self, ws): self.active_connections.remove(ws)
    async def broadcast(self, msg):
        for conn in self.active_connections: await conn.send_text(msg)
manager = ConnectionManager()

@app.on_event("startup")
def on_startup():
    # --- INÍCIO DA MUDANÇA ---
    # Pega o "gerente" principal (event loop) que o Uvicorn está usando...
    loop = asyncio.get_running_loop()
    # ...e entrega o "ramal" dele para o módulo de resposta.
    response_actions.set_event_loop(loop)
    # --- FIM DA MUDANÇA ---

    threading.Thread(target=load_threat_intelligence).start()
    threading.Thread(target=start_sniffing, daemon=True).start()

@app.websocket("/ws/data")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await asyncio.sleep(1)
            
            throughput_data = get_and_clear_old_data()
            if throughput_data:
                await manager.broadcast(json.dumps({"type": "throughput_data", "payload": throughput_data}))
            
            alerts = get_new_alerts()
            for alert in alerts:
                await manager.broadcast(json.dumps(alert))
    except WebSocketDisconnect:
        manager.disconnect(websocket)