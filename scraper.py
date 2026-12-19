
import requests
import csv
import time

from bs4 import BeautifulSoup
from urllib.parse import urljoin

# Website URL
base_url = "https://books.toscrape.com/"
next_page = base_url

# Store all scraped books
books = []

# Browser-like request headers
headers = {
    "User-Agent": "Mozilla/5.0"
}

# Scrape all available pages
while next_page:

    print("Scraping:", next_page)

    try:
        response = requests.get(
            next_page,
            headers=headers,
            timeout=15
        )
        response.raise_for_status()

    except requests.RequestException as error:
        print("Request failed:", error)
        break

    soup = BeautifulSoup(response.text, "html.parser")

    # Find all book containers
    book_items = soup.find_all(
        "article",
        class_="product_pod"
    )

    for item in book_items:

        # Extract book title
        title = item.h3.a["title"]

        # Extract book price
        price = item.find(
            "p",
            class_="price_color"
        ).text.strip()

        # Extract availability
        availability = item.find(
            "p",
            class_="instock availability"
        ).text.strip()

        # Extract star rating
        rating = item.find(
            "p",
            class_="star-rating"
        )["class"][1]

        # Extract product URL
        product_url = urljoin(
            next_page,
            item.h3.a["href"]
        )

        # Store book information
        books.append({
            "Title": title,
            "Price": price,
            "Availability": availability,
            "Rating": rating,
            "URL": product_url
        })

    # Find next page
    next_button = soup.find(
        "li",
        class_="next"
    )

    if next_button:
        next_page = urljoin(
            next_page,
            next_button.a["href"]
        )
    else:
        next_page = None

    time.sleep(1)

# Save results to CSV
with open(
    "books.csv",
    "w",
    newline="",
    encoding="utf-8-sig"
) as file:

    fieldnames = [
        "Title",
        "Price",
        "Availability",
        "Rating",
        "URL"
    ]

    writer = csv.DictWriter(
        file,
        fieldnames=fieldnames
    )

    writer.writeheader()
    writer.writerows(books)

print("Scraping completed!")
print("Total books collected:", len(books))
print("Data saved to books.csv")
