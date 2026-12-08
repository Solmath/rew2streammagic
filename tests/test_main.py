import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from rew2streammagic.main import connect_and_apply_eq


class ConnectAndApplyEQTests(unittest.IsolatedAsyncioTestCase):
    async def test_missing_eq_readback_fails(self):
        client = SimpleNamespace(
            info=SimpleNamespace(api_version="1.9"),
            audio=SimpleNamespace(user_eq=None),
            set_equalizer_params=AsyncMock(),
        )
        context = AsyncMock()
        context.__aenter__.return_value = client

        with (
            patch("rew2streammagic.main.StreamMagicClient", return_value=context),
            self.assertLogs("rew2streammagic.main", level="ERROR") as logs,
        ):
            result = await connect_and_apply_eq("192.168.1.1", [])

        self.assertFalse(result)
        self.assertIn("Device did not report the applied EQ settings.", logs.output[0])
        client.set_equalizer_params.assert_awaited_once_with([])

    async def test_available_eq_readback_succeeds(self):
        client = SimpleNamespace(
            info=SimpleNamespace(api_version="1.9"),
            audio=SimpleNamespace(user_eq=SimpleNamespace(enabled=True, bands=[])),
            set_equalizer_params=AsyncMock(),
        )
        context = AsyncMock()
        context.__aenter__.return_value = client

        with patch("rew2streammagic.main.StreamMagicClient", return_value=context):
            result = await connect_and_apply_eq("192.168.1.1", [])

        self.assertTrue(result)
        client.set_equalizer_params.assert_awaited_once_with([])


if __name__ == "__main__":
    unittest.main()
