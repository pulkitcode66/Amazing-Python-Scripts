"""Scrape supported MagicBricks listing cards into CSV rows.

The parsing boundary is deliberately small: ``parse_listing_cards`` accepts the
card objects returned by BeautifulSoup's ``find_all`` call. An empty iterable is
supported and returns ``[]``. A non-empty card is supported when it has the
standard or luxury price and area fields together with a title that contains
``sale`` or ``Sale`` and a carpet-area field. Other markup is owned by the
site and is intentionally not given a new rejection policy here.
"""


HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.12; rv:55.0) Gecko/20100101 Firefox/55.0",
}


def parse_listing_card(item):
    """Return one CSV-ready dictionary from one supported listing card."""
    item_data = {}

    try:
        price = item.find("div", {"class": "m-srp-card__price"}).text
        item_data["Price"] = price.replace("\n", "").replace(" ", "").replace("₹", "").split()[0]
    except AttributeError:
        price = item.find("span", {"class": "luxury-srp-card__price"}).text
        item_data["Price"] = price.replace("\n", "").replace(" ", "").replace("₹", "").split()[0]

    try:
        price_per_sqft = item.find("div", {"class": "m-srp-card__area"}).text
        item_data["Pricepersqft"] = price_per_sqft.replace("₹", "").split()[0]
    except AttributeError:
        try:
            price_per_sqft = item.find("span", {"class": "luxury-srp-card__sqft"}).text
            item_data["Pricepersqft"] = price_per_sqft.replace("\n", "").replace(" ", "").replace("₹", "").split()[0]
        except AttributeError:
            item_data["Pricepersqft"] = None

    try:
        item_data["Size"] = item.find("span", {"class": "m-srp-card__title__bhk"}).text.replace("\n", "").strip()[0:5]
    except AttributeError:
        item_data["Size"] = None

    title = item.find("span", {"class": "m-srp-card__title"})
    words = title.text.replace("in", "").split()
    for index, word in enumerate(words):
        if word in {"sale", "Sale"}:
            break
    item_data["Address"] = "".join(f"{word} " for word in words[index + 1 :])

    try:
        item_data["Carpet Area"] = item.find("div", {"class": "m-srp-card__summary__info"}).text
    except AttributeError:
        item_data["Carpet Area"] = item.find("div", {"class": "luxury-srp-card__area__value"}).text

    return item_data


def parse_listing_cards(cards):
    """Parse supported cards; the explicit empty-card boundary returns ``[]``."""
    return [parse_listing_card(card) for card in cards]


def main():
    """Fetch the live page and write the parsed listing rows to ``scraped.csv``."""
    import pandas
    import requests
    from bs4 import BeautifulSoup

    response = requests.get(
        "https://www.magicbricks.com/ready-to-move-flats-in-new-delhi-pppfs",
        headers=HEADERS,
    )
    soup = BeautifulSoup(response.content, "html.parser")
    cards = soup.find_all("div", {"class": "flex relative clearfix m-srp-card__container"})
    pandas.DataFrame(parse_listing_cards(cards)).to_csv("./Real Estate Webscrapper/scraped.csv")


if __name__ == "__main__":
    main()
