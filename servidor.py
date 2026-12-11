#!/usr/bin/env python3
"""Servidor multijogador do Léo na Floresta (mesmo Wi-Fi).

1) pip install aiohttp
2) python servidor.py
3) No máximo 5 jogadores por partida. Todos os celulares/PCs no MESMO Wi-Fi abrem o endereço mostrado (http://IP:8080)

Senha da sala (opcional): defina a variável de ambiente SENHA_SALA antes de
iniciar o servidor. Sem ela, qualquer pessoa no Wi-Fi pode entrar; com ela,
só entra quem digitar a senha na tela inicial do jogo:

    SENHA_SALA=minhasenha python servidor.py

Limites por jogador: no máximo 10 mensagens de chat por minuto e no máximo
30 mensagens de posição/snapshot por segundo (o excesso é descartado;
abuso repetido de chat fecha a conexão). Avatares continuam limitados a
220 KB em PNG base64.
"""
import hmac
import json
import os
import socket
import time
from collections import deque
from aiohttp import web, WSMsgType

AQUI = os.path.dirname(os.path.abspath(__file__))
PORTA = 8080
MAX_JOGADORES = 5
clientes = {}
estado = {"host": None, "world": None, "n": 0}
slots = {}
avatares = {}
PREFIXO_IMG = "data:image/png;base64,"
MAX_IMG = 220000
SENHA_SALA = os.environ.get("SENHA_SALA", "").strip()
# Limites por jogador (anti-abuso)
MAX_CHAT_POR_MINUTO = 10
MAX_POS_POR_SEGUNDO = 30
MAX_EXCESSOS_CHAT = 3  # excessos de chat seguidos -> fecha a conexão


def _dentro_da_janela(fila, agora, janela):
    while fila and fila[0] <= agora - janela:
        fila.popleft()
    return fila


def _senha_correta(senha_recebida):
    """Compara a senha sem vazar o tempo de comparação."""
    if not SENHA_SALA:
        return True
    return hmac.compare_digest(str(senha_recebida or ""), SENHA_SALA)


async def para_todos(dados, exceto=None):
    txt = json.dumps(dados)
    for k, w in list(clientes.items()):
        if k != exceto:
            try:
                await w.send_str(txt)
            except Exception:
                pass


async def ws_handler(req):
    ws = web.WebSocketResponse(heartbeat=20)
    await ws.prepare(req)
    if not _senha_correta(req.query.get("senha", "")):
        await ws.send_json({"t": "senha"})
        await ws.close()
        return ws
    if len(clientes) >= MAX_JOGADORES:
        await ws.send_json({"t": "cheio"})
        await ws.close()
        return ws
    estado["n"] += 1
    cid = "j%d" % estado["n"]
    clientes[cid] = ws
    chat_janela = deque()
    pos_janela = deque()
    excessos_chat = 0
    slot = next(i for i in range(MAX_JOGADORES) if i not in slots.values())
    slots[cid] = slot
    if estado["host"] is None:
        estado["host"] = cid
    await ws.send_json({"t": "hello", "id": cid, "host": estado["host"] == cid, "slot": slot,
                        "avatars": dict(avatares),
                        "world": estado["world"]})
    print("+ jogador", cid, "| online:", len(clientes))
    try:
        async for msg in ws:
            if msg.type != WSMsgType.TEXT:
                continue
            try:
                d = json.loads(msg.data)
            except ValueError:
                continue
            if not isinstance(d, dict) or "t" not in d:
                continue
            if d["t"] in ("p", "snap"):
                agora = time.monotonic()
                _dentro_da_janela(pos_janela, agora, 1.0)
                if len(pos_janela) >= MAX_POS_POR_SEGUNDO:
                    continue  # descarta o excesso de posição/snapshot
                pos_janela.append(agora)
            if d["t"] == "snap":
                if cid != estado["host"]:
                    continue
                estado["world"] = d
            if d["t"] == "chat":
                agora = time.monotonic()
                _dentro_da_janela(chat_janela, agora, 60.0)
                if len(chat_janela) >= MAX_CHAT_POR_MINUTO:
                    excessos_chat += 1
                    if excessos_chat >= MAX_EXCESSOS_CHAT:
                        await ws.send_json({"t": "limite"})
                        await ws.close()
                        return ws
                    continue  # descarta o excesso de chat
                chat_janela.append(agora)
                excessos_chat = 0
                txt = " ".join(str(d.get("txt", "")).split())[:120]
                if not txt:
                    continue
                d["txt"] = txt
            if d["t"] == "av":
                img = d.get("img")
                if img is None:
                    avatares.pop(cid, None)
                elif isinstance(img, str) and img.startswith(PREFIXO_IMG) and len(img) <= MAX_IMG:
                    avatares[cid] = img
                else:
                    continue
            d["from"] = cid
            alvo = d.get("to")
            txt = json.dumps(d)
            for k, w in list(clientes.items()):
                if k == cid or (alvo and k != alvo):
                    continue
                try:
                    await w.send_str(txt)
                except Exception:
                    pass
    finally:
        clientes.pop(cid, None)
        slots.pop(cid, None)
        avatares.pop(cid, None)
        print("- jogador", cid, "| online:", len(clientes))
        await para_todos({"t": "leave", "from": cid})
        if estado["host"] == cid:
            estado["host"] = next(iter(clientes), None)
            if estado["host"]:
                await para_todos({"t": "host", "id": estado["host"]})
            else:
                estado["world"] = None
    return ws


async def pagina(req):
    return web.FileResponse(os.path.join(AQUI, "index.html"))


def ip_local():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "SEU-IP"


app = web.Application()
app.add_routes([web.get("/", pagina), web.get("/ws", ws_handler)])

if __name__ == "__main__":
    print("\n  Léo na Floresta - Multijogador")
    print("  Sala com senha: " + ("sim (SENHA_SALA definida)" if SENHA_SALA else "não"))
    print("  Abra no celular (mesmo Wi-Fi):  http://%s:%d\n" % (ip_local(), PORTA))
    web.run_app(app, host="0.0.0.0", port=PORTA, print=None)
