"""Regression tests for command spacing on the i-soft PRO."""

import asyncio
import time
import unittest
from unittest.mock import AsyncMock, Mock, patch

from custom_components.jucontrol_local import api_client


class CommandIntervalTests(unittest.IsolatedAsyncioTestCase):
    async def test_paces_concurrent_requests_even_after_an_error(self) -> None:
        starts = []
        ends = []

        async def request(url):
            starts.append(time.monotonic())
            try:
                await asyncio.sleep(0)
                if url.endswith("/0600"):
                    raise api_client.JudoCommandError("400")
                return "310502"
            finally:
                ends.append(time.monotonic())

        interval = 0.03
        with patch.object(api_client, "_PRO_COMMAND_INTERVAL", interval):
            client = api_client.JudoApiClient(
                "device", "user", "pw", Mock(), device_type=0x4B
            )
            with patch.object(client, "_request", side_effect=request) as send:
                results = await asyncio.gather(
                    client.get_device_number(),
                    client.send_command("01", "00"),
                    return_exceptions=True,
                )

        self.assertIsInstance(results[0], api_client.JudoCommandError)
        self.assertEqual(results[1], "310502")
        self.assertEqual(send.await_count, 2)
        self.assertGreaterEqual(starts[1] - ends[0], interval - 0.001)

    async def test_discovery_paces_the_following_serial_read(self) -> None:
        cases = (("4B", True), ("58", True), ("4C", True), ("33", False), ("00", False))
        for device_type, paced in cases:
            with self.subTest(device_type=device_type):
                client = api_client.JudoApiClient("device", "user", "pw", Mock())
                responses = AsyncMock(side_effect=[device_type, "01000000"])
                with patch.object(client, "_request", responses), patch.object(
                    api_client.asyncio, "sleep", new_callable=AsyncMock
                ) as wait:
                    self.assertEqual(await client.get_device_type(), int(device_type, 16))
                    wait.assert_not_awaited()
                    self.assertEqual(await client.get_device_number(), 1)
                if paced:
                    wait.assert_awaited_once()
                    self.assertGreater(wait.await_args.args[0], 0)
                else:
                    wait.assert_not_awaited()
