#!/usr/bin/env python3
"""Regression tests for the ANE HWX parser used by the S10 seed patchers."""

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import ane_offset_finder as hwx


class AneOffsetFinderTests(unittest.TestCase):
    def test_parses_existing_read_template_maps(self):
        data = (ROOT / "resources" / "read_template.hwx").read_bytes()
        subtype, runtime, symtab = hwx.parse_model(data)

        self.assertEqual(subtype, 7)
        maps = hwx.find_maps(data, runtime, symtab)
        pairs = {(item["type"], item["plane"]) for item in maps}
        self.assertIn((0x00080002, 237), pairs)
        self.assertIn((0x00080001, 238), pairs)

    def test_parses_existing_zero_template_maps(self):
        data = (ROOT / "resources" / "zero_template.hwx").read_bytes()
        subtype, runtime, symtab = hwx.parse_model(data)

        self.assertEqual(subtype, 7)
        maps = hwx.find_maps(data, runtime, symtab)
        pairs = {(item["type"], item["plane"]) for item in maps}
        self.assertIn((0x00080002, 105), pairs)
        self.assertIn((0x00080001, 106), pairs)


if __name__ == "__main__":
    unittest.main()
