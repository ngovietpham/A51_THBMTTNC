import argparse
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tornado.websocket import websocket_connect
from tornado.httpclient import HTTPClientError


async def follow(url, count=0):
    received = 0
    while True:
        connection = None
        try:
            connection = await websocket_connect(url, connect_timeout=5)
            print("Đã kết nối:", url, flush=True)
            while True:
                message = await connection.read_message()
                if message is None:
                    break
                print("Trái cây:", message, flush=True)
                received += 1
                if count and received >= count:
                    return
        except (OSError, HTTPClientError, asyncio.TimeoutError) as exc:
            print("Mất kết nối:", exc, flush=True)
        finally:
            if connection:
                connection.close()
        await asyncio.sleep(3)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--url", default="ws://127.0.0.1:8888/websocket")
    p.add_argument("--count", type=int, default=0)
    args = p.parse_args()
    try:
        asyncio.run(follow(args.url, args.count))
    except KeyboardInterrupt:
        pass
