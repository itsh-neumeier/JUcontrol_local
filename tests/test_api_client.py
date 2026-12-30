"""Tests for the JUDO REST API client."""

import unittest

from custom_components.jucontrol_local.api_client import parse_version


class ParseVersionTests(unittest.TestCase):
    """Check device-specific firmware version formats."""

    def test_isoft_pro_uses_numeric_patch_byte(self) -> None:
        # JUDO's i-soft PRO command table gives 0C0001 as version 1.0.12.
        self.assertEqual(parse_version("0c0001", is_isoft_pro=True), "1.0.12")
        self.assertEqual(parse_version("280502", is_isoft_pro=True), "2.5.40")
        self.assertEqual(parse_version("310502", is_isoft_pro=True), "2.5.49")

    def test_other_devices_keep_letter_suffix_format(self) -> None:
        self.assertEqual(parse_version("6b1502"), "2.21k")
        self.assertEqual(parse_version("310502"), "2.51")


if __name__ == "__main__":
    unittest.main()
