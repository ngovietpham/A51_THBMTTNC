import argparse
import asyncio
import random
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tornado.httpserver
import tornado.ioloop
import tornado.netutil
import tornado.web
import tornado.websocket


class FruitHandler(tornado.websocket.WebSocketHandler):
    def initialize(self, service):
        self.service = service

    def open(self):
        self.service.clients.add(self)
        self.service.log("Một client đã theo dõi trái cây")

    def on_close(self):
        self.service.clients.discard(self)


class WebService:
    def __init__(self, host="127.0.0.1", port=8888, log=print):
        self.host, self.port, self.log = host, port, log
        self.clients = set()
        self.ready = threading.Event()
        self.error = None
        self.fruits = ["Táo", "Chuối", "Cam", "Nho", "Dưa hấu"]

    def start(self):
        self.thread = threading.Thread(target=self.serve, daemon=True)
        self.thread.start()
        if not self.ready.wait(10):
            raise TimeoutError("WebSocket chưa khởi động")
        if self.error:
            raise self.error
        return self.port

    def serve(self):
        asyncio.set_event_loop(asyncio.new_event_loop())
        self.loop = tornado.ioloop.IOLoop.current()
        try:
            app = tornado.web.Application([
                (r"/websocket/?", FruitHandler, {"service": self}),
            ], websocket_ping_interval=10, websocket_ping_timeout=10)
            sockets = tornado.netutil.bind_sockets(self.port, address=self.host)
            self.port = sockets[0].getsockname()[1]
            self.http = tornado.httpserver.HTTPServer(app, max_buffer_size=2_000_000)
            self.http.add_sockets(sockets)
            self.periodic = tornado.ioloop.PeriodicCallback(self.broadcast, 3000)
            self.periodic.start()
            self.log(f"WebSocket: ws://{self.host}:{self.port}/websocket")
            self.ready.set()
            self.loop.start()
        except Exception as exc:
            self.error = exc
            self.ready.set()
        finally:
            self.loop.close(all_fds=True)

    async def broadcast(self):
        fruit = random.choice(self.fruits)
        for client in tuple(self.clients):
            try:
                await client.write_message(fruit)
            except tornado.websocket.WebSocketClosedError:
                self.clients.discard(client)
        if self.clients:
            self.log(f"Gửi {fruit} tới {len(self.clients)} client")

    def stop(self):
        if not self.ready.is_set() or self.error or not self.thread.is_alive():
            return

        async def finish():
            self.periodic.stop()
            for client in tuple(self.clients):
                client.close()
            self.http.stop()
            await self.http.close_all_connections()
            self.loop.stop()

        self.loop.add_callback(finish)
        if threading.current_thread() is not self.thread:
            self.thread.join(timeout=5)
        self.log("Đã dừng WebSocket server")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=8888)
    args = p.parse_args()
    server = WebService(port=args.port)
    server.start()
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        server.stop()
