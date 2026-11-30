"""Focused boundary checks for Real Estate Webscrapper.

The test inputs are literal card fields instead of live HTML so no network is
needed. The source-line messages identify the contract that makes each input
supported.
"""

import importlib.util
import inspect
from pathlib import Path
import unittest


SOURCE = Path(__file__).parents[1] / "Real Estate Webscrapper" / "real_estate_webscrapper.py"
SPEC = importlib.util.spec_from_file_location("real_estate_webscrapper", SOURCE)
SCRAPER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SCRAPER)


class Node:
    def __init__(self, text):
        self.text = text


class StandardListing:
    """Small literal stand-in for the supported BeautifulSoup card protocol."""

    def __init__(self):
        self.nodes = {
            ("div", "m-srp-card__price"): Node("\n₹ 50 L\n"),
            ("div", "m-srp-card__area"): Node("₹ 5000 per sq ft"),
            ("span", "m-srp-card__title__bhk"): Node("\n2 BHK\n"),
            ("span", "m-srp-card__title"): Node("2 BHK Flat for sale in Delhi"),
            ("div", "m-srp-card__summary__info"): Node("1000 sq.ft."),
        }

    def find(self, tag, attributes):
        return self.nodes.get((tag, attributes["class"]))


ORDINARY_EXPECTED = {
    "Price": "50L",
    "Pricepersqft": "5000",
    "Size": "2 BHK",
    "Address": "Delhi ",
    "Carpet Area": "1000 sq.ft.",
}


class ListingBoundaryTests(unittest.TestCase):
    def test_empty_cards_are_a_supported_boundary(self):
        source_line = inspect.getsourcelines(SCRAPER.parse_listing_cards)[1]
        self.assertEqual(
            SCRAPER.parse_listing_cards([]),
            [],
            f"Source line {source_line} documents the supported empty-card boundary.",
        )

    def test_one_standard_card_has_the_literal_expected_row(self):
        source_line = inspect.getsourcelines(SCRAPER.parse_listing_card)[1]
        self.assertEqual(
            SCRAPER.parse_listing_cards([StandardListing()]),
            [ORDINARY_EXPECTED],
            f"Source line {source_line} defines the supported standard-card protocol.",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
