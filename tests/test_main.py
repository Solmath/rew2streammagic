import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from rew2streammagic.main import connect_and_apply_eq, main, parse_eq_file


class ParseEQFileTests(unittest.TestCase):
    def setUp(self):
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "filters.txt"

    def write_filters(self, *lines):
        self.path.write_text("\n".join(lines), encoding="utf-8")

    def test_gain_boundaries_and_unused_filters(self):
        self.write_filters(
            "Filter 1: ON PK Fc 100 Hz Gain -6 dB Q 1",
            "Filter 7: ON PK Fc 200 Hz Gain +3 dB Q 1",
            "Filter 8: ON None",
        )

        bands = parse_eq_file(self.path)

        self.assertEqual([(band.index, band.gain) for band in bands], [(0, -6), (6, 3)])

    def test_rejects_gains_outside_device_range(self):
        for gain in ("-6.01", "3.01", "+3.01"):
            with self.subTest(gain=gain):
                self.write_filters(f"Filter 1: ON PK Fc 100 Hz Gain {gain} dB Q 1")
                with self.assertRaisesRegex(ValueError, "gain.*-6.*3"):
                    parse_eq_file(self.path)

    def test_rejects_unparseable_gain(self):
        self.write_filters("Filter 1: ON PK Fc 100 Hz Gain 4e0 dB Q 1")
        with self.assertRaisesRegex(ValueError, "Invalid gain"):
            parse_eq_file(self.path)

    def test_rejects_invalid_band_numbers(self):
        for number in (0, 8):
            with self.subTest(number=number):
                self.write_filters(f"Filter {number}: ON PK Fc 100 Hz Gain 0 dB Q 1")
                with self.assertRaisesRegex(ValueError, "band.*1.*7"):
                    parse_eq_file(self.path)

    def test_rejects_more_than_seven_active_bands(self):
        self.write_filters(
            *(
                f"Filter {number}: ON PK Fc 100 Hz Gain 0 dB Q 1"
                for number in range(1, 8)
            ),
            "Filter 1: ON PK Fc 200 Hz Gain 0 dB Q 1",
        )
        with self.assertRaisesRegex(ValueError, "seven|7"):
            parse_eq_file(self.path)


class MainValidationTests(unittest.IsolatedAsyncioTestCase):
    async def test_invalid_gain_fails_without_connecting(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "filters.txt"
            path.write_text(
                "Filter 1: ON PK Fc 100 Hz Gain 3.1 dB Q 1", encoding="utf-8"
            )
            with (
                patch(
                    "rew2streammagic.main.connect_and_apply_eq", new_callable=AsyncMock
                ) as connect,
                self.assertLogs("rew2streammagic.main", level="ERROR"),
            ):
                result = await main(path, "192.168.1.1")

        self.assertEqual(result, 1)
        connect.assert_not_awaited()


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
