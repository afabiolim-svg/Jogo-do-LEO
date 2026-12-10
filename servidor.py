#!/usr/bin/env python3
"""Servidor multijogador do Léo na Floresta (mesmo Wi-Fi).

1) pip install aiohttp
2) python servidor.py
3) No máximo 5 jogadores por partida. Todos os celulares/PCs no MESMO Wi-Fi abrem o endereço mostrado (http://IP:8080)
"""
import json
import os
import socket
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
    if len(clientes) >= MAX_JOGADORES:
        await ws.send_json({"t": "cheio"})
        await ws.close()
        return ws
    estado["n"] += 1
    cid = "j%d" % estado["n"]
    clientes[cid] = ws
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
            if d["t"] == "snap":
                if cid != estado["host"]:
                    continue
                estado["world"] = d
            if d["t"] == "chat":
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
    print("  Abra no celular (mesmo Wi-Fi):  http://%s:%d\n" % (ip_local(), PORTA))
    web.run_app(app, host="0.0.0.0", port=PORTA, print=None)
