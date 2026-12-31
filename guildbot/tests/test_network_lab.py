import asyncio
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import network_lab


class NetworkLabTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        with network_lab.LOCK:
            network_lab.CLIENTS.clear()
        self.server = await asyncio.start_server(
            lambda r, w: network_lab.client_handler(r, w, "test-secret"),
            "127.0.0.1", 0
        )
        self.port = self.server.sockets[0].getsockname()[1]

    async def asyncTearDown(self):
        self.server.close()
        await self.server.wait_closed()
        await asyncio.sleep(0.05)

    async def test_rejects_bad_token(self):
        reader, writer = await asyncio.open_connection("127.0.0.1", self.port)
        writer.write((json.dumps({"type":"hello","bot_id":"bad","token":"wrong"})+"\n").encode())
        await writer.drain()
        response = json.loads((await reader.readline()).decode())
        self.assertFalse(response["ok"])
        writer.close()
        await writer.wait_closed()

    async def test_registers_client_and_counts_heartbeat(self):
        reader, writer = await asyncio.open_connection("127.0.0.1", self.port)
        writer.write((json.dumps({"type":"hello","bot_id":"unit-bot","token":"test-secret","pid":123})+"\n").encode())
        await writer.drain()
        self.assertTrue(json.loads((await reader.readline()).decode())["ok"])
        writer.write((json.dumps({"type":"heartbeat"})+"\n").encode())
        await writer.drain()
        await asyncio.sleep(0.05)
        with network_lab.LOCK:
            item = dict(network_lab.CLIENTS["unit-bot"])
        self.assertEqual(item["status"], "online")
        self.assertEqual(item["heartbeats"], 1)
        writer.close()
        await writer.wait_closed()
        await asyncio.sleep(0.05)
        with network_lab.LOCK:
            self.assertEqual(network_lab.CLIENTS["unit-bot"]["status"], "offline")


if __name__ == "__main__":
    unittest.main()
