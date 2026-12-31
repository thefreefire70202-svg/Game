#!/usr/bin/env python3
"""GuildBot Network Lab: real independent TCP clients + live HTTP dashboard.

This tests networking/hosting only. It does not connect to Free Fire.
For remote use, keep traffic inside a trusted VPN/private network; this demo
uses plain TCP and is not suitable for exposure directly to the public internet.
"""
from __future__ import annotations
import argparse, asyncio, hmac, json, os, secrets, signal, subprocess, sys, threading, time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

CLIENTS: dict[str, dict] = {}
LOCK = threading.Lock()
STARTED = time.time()


def stamp():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def state():
    with LOCK:
        rows = [dict(v) for v in CLIENTS.values()]
    rows.sort(key=lambda x: x["bot_id"])
    return {"service": "GuildBot Network Lab", "game_integration": False,
            "online": sum(x["status"] == "online" for x in rows),
            "seen": len(rows), "uptime_seconds": round(time.time()-STARTED, 1),
            "clients": rows}


class Dashboard(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api":
            body = json.dumps(state(), indent=2).encode()
            self.send_response(200); self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body))); self.end_headers()
            self.wfile.write(body); return
        page = """<!doctype html><html><head><meta name=viewport content='width=device-width,initial-scale=1'>
<title>GuildBot Network Lab</title><style>
body{font:16px system-ui;background:#101722;color:#edf3ff;margin:20px}
.card{background:#1d2939;padding:14px;border-radius:12px;margin:10px 0}
.ok{color:#62e6a0}.bad{color:#ff9292}small{color:#b8c5d8}
</style></head><body><h2>GuildBot Network Lab</h2>
<p>Live independent TCP clients. This is not Free Fire activity.</p>
<div id=summary class=card>Connecting…</div><div id=list></div>
<script>async function tick(){try{let d=await(await fetch('/api')).json();
summary.innerHTML='<b>'+d.online+'</b> online / '+d.seen+' seen · uptime '+d.uptime_seconds+'s';
list.innerHTML=d.clients.map(x=>'<div class=card><b>'+x.bot_id+'</b> <span class='+
(x.status==='online'?'ok':'bad')+'>'+x.status+'</span><br><small>PID '+x.pid+
' · '+x.address+' · heartbeats '+x.heartbeats+' · last '+x.last_seen+'</small></div>').join('')
||'No clients yet'}catch(e){summary.textContent='Dashboard API unavailable'}}tick();setInterval(tick,1200)</script>
</body></html>"""
        body=page.encode(); self.send_response(200)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
    def log_message(self, *_): pass


async def client_handler(reader, writer, shared_token):
    bot_id = None
    peer = writer.get_extra_info("peername")
    try:
        raw = await asyncio.wait_for(reader.readline(), 10)
        hello = json.loads(raw.decode())
        supplied = str(hello.get("token", ""))
        if hello.get("type") != "hello" or not hmac.compare_digest(supplied, shared_token):
            writer.write(b'{"ok":false,"error":"unauthorized"}\n'); await writer.drain(); return
        bot_id = str(hello.get("bot_id", ""))[:64]
        if not bot_id or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_." for c in bot_id):
            return
        with LOCK:
            CLIENTS[bot_id] = {"bot_id":bot_id,"status":"online","pid":int(hello.get("pid",0)),
                "address":str(peer),"connected_at":stamp(),"last_seen":stamp(),"heartbeats":0}
        writer.write(b'{"ok":true,"type":"welcome"}\n'); await writer.drain()
        while True:
            raw = await asyncio.wait_for(reader.readline(), 20)
            if not raw: break
            msg = json.loads(raw.decode())
            if msg.get("type") == "heartbeat":
                with LOCK:
                    if bot_id in CLIENTS:
                        CLIENTS[bot_id]["last_seen"] = stamp()
                        CLIENTS[bot_id]["heartbeats"] += 1
            elif msg.get("type") == "stop":
                break
    except (asyncio.TimeoutError, ConnectionError, ValueError, json.JSONDecodeError):
        pass
    finally:
        if bot_id:
            with LOCK:
                if bot_id in CLIENTS:
                    CLIENTS[bot_id]["status"] = "offline"
                    CLIENTS[bot_id]["last_seen"] = stamp()
        writer.close()
        try: await writer.wait_closed()
        except Exception: pass


async def serve(host, port, token):
    server = await asyncio.start_server(lambda r,w: client_handler(r,w,token), host, port)
    print("[SERVER] TCP listening:", ", ".join(str(s.getsockname()) for s in server.sockets or []), flush=True)
    async with server: await server.serve_forever()


async def run_client(bot_id, host, port, token, interval):
    while True:
        writer = None
        try:
            reader, writer = await asyncio.open_connection(host, port)
            hello={"type":"hello","bot_id":bot_id,"pid":os.getpid(),"token":token}
            writer.write((json.dumps(hello)+"\n").encode()); await writer.drain()
            answer=json.loads((await asyncio.wait_for(reader.readline(),5)).decode())
            if not answer.get("ok"): raise PermissionError("server rejected client")
            print(f"[{bot_id}] connected to {host}:{port}", flush=True)
            seq=0
            while True:
                seq+=1
                writer.write((json.dumps({"type":"heartbeat","sequence":seq,"at":stamp()})+"\n").encode())
                await writer.drain(); await asyncio.sleep(interval)
        except PermissionError as exc:
            print(f"[{bot_id}] {exc}; stopping", flush=True); return
        except (OSError, asyncio.TimeoutError, ConnectionError, ValueError):
            print(f"[{bot_id}] connection lost; retrying in 3s", flush=True)
            await asyncio.sleep(3)
        finally:
            if writer:
                writer.close()
                try: await writer.wait_closed()
                except Exception: pass


def dashboard(host, port):
    srv=ThreadingHTTPServer((host,port),Dashboard)
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    print(f"[DASHBOARD] http://{host}:{port}/  (API: /api)",flush=True)
    return srv


async def run_local(a):
    token=a.token or secrets.token_urlsafe(32)
    print("[AUTH] Shared test token (keep private):",token,flush=True)
    http=dashboard(a.dashboard_host,a.dashboard_port)
    server_task=asyncio.create_task(serve(a.host,a.port,token))
    await asyncio.sleep(.4)
    children=[]
    try:
        for i in range(1,a.bots+1):
            bid=f"test-bot-{i:02d}"
            cmd=[sys.executable,str(Path(__file__).resolve()),"client","--id",bid,
                 "--host",a.client_host,"--port",str(a.port),"--token",token,
                 "--interval",str(a.interval)]
            children.append(subprocess.Popen(cmd,stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL))
        print(f"[LAB] Started {len(children)} independent processes. Ctrl+C stops all.",flush=True)
        while True: await asyncio.sleep(1)
    finally:
        for p in children:
            if p.poll() is None: p.terminate()
        for p in children:
            try: p.wait(timeout=3)
            except subprocess.TimeoutExpired: p.kill()
        http.shutdown(); server_task.cancel()
        try: await server_task
        except asyncio.CancelledError: pass


def main():
    p=argparse.ArgumentParser(description="GuildBot real TCP networking test (not a game bot)")
    sub=p.add_subparsers(dest="cmd",required=True)
    r=sub.add_parser("run",help="start server, dashboard and N independent local clients")
    r.add_argument("--bots",type=int,default=10); r.add_argument("--host",default="127.0.0.1")
    r.add_argument("--client-host",default="127.0.0.1"); r.add_argument("--port",type=int,default=8765)
    r.add_argument("--dashboard-host",default="127.0.0.1"); r.add_argument("--dashboard-port",type=int,default=8080)
    r.add_argument("--interval",type=float,default=3); r.add_argument("--token")
    s=sub.add_parser("server",help="run a server for remote clients on a trusted private network")
    s.add_argument("--host",default="127.0.0.1"); s.add_argument("--port",type=int,default=8765); s.add_argument("--token",required=True)
    c=sub.add_parser("client",help="connect one independent client process")
    c.add_argument("--id",required=True); c.add_argument("--host",default="127.0.0.1")
    c.add_argument("--port",type=int,default=8765); c.add_argument("--token",required=True)
    c.add_argument("--interval",type=float,default=3)
    a=p.parse_args()
    if a.cmd=="run":
        if not 1<=a.bots<=100: p.error("--bots must be 1..100")
        if a.interval<1: p.error("--interval must be at least 1 second")
        if a.host not in ("127.0.0.1","localhost","0.0.0.0"): p.error("unsupported bind host")
        try: asyncio.run(run_local(a))
        except KeyboardInterrupt: print("\n[LAB] stopped")
    elif a.cmd=="server":
        try: asyncio.run(serve(a.host,a.port,a.token))
        except KeyboardInterrupt: print("\n[SERVER] stopped")
    else:
        if a.interval<1: p.error("--interval must be at least 1 second")
        try: asyncio.run(run_client(a.id,a.host,a.port,a.token,a.interval))
        except KeyboardInterrupt: print(f"\n[{a.id}] stopped")


if __name__=="__main__": main()
