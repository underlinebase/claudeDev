import requests
import urllib.parse
import csv
from bs4 import BeautifulSoup

# Konfiguration
TOKEN = "xxxxx"  # Dein scrape.do Token
TARGET_URLS = [
    "https://www.autodoc.de/search?keyword=8A0794P",
]


def fetch_and_save_html(token: str, target_url: str, save_path: str = "autodoc_raw.html") -> BeautifulSoup:
    """
    Ruft die Seite ab und speichert das HTML zur Analyse.
    """
    api_url = f"https://api.scrape.do/?token={token}&url={urllib.parse.quote_plus(target_url)}"
    print(f"Fetching: {api_url}")
    resp = requests.get(api_url, timeout=30)
    resp.raise_for_status()

    # HTML speichern für Analyse
    with open(save_path, "w", encoding="utf-8") as f:
        f.write(resp.text)
    print(f"HTML gespeichert in: {save_path}")

    return BeautifulSoup(resp.text, "html.parser")


def extract_products_from_listing(soup: BeautifulSoup) -> list:
    """
    Extrahiert Produkte aus der listing-list.
    """
    products = []

    # Suche nach dem Haupt-Container
    listing_container = soup.find("div", class_="listing-list")

    if not listing_container:
        print("WARNUNG: Kein div.listing-list gefunden!")
        # Fallback: Suche nach alternativen Containern
        listing_container = soup.find("div", {"id": "listing-list"})
        if not listing_container:
            listing_container = soup  # Nutze gesamtes Dokument

    # Suche nach Produkt-Items (verschiedene mögliche Strukturen)
    product_items = []

    # Versuche verschiedene Selektoren
    possible_selectors = [
        {"class_": "product-item"},
        {"class_": "listing-item"},
        {"class_": "product"},
        {"class_": lambda x: x and "product" in x.lower()},
    ]

    for selector in possible_selectors:
        product_items = listing_container.find_all("div", selector)
        if product_items:
            print(f"Gefunden mit Selektor {selector}: {len(product_items)} Items")
            break

    if not product_items:
        print("Keine Produkt-Items mit Standard-Selektoren gefunden.")
        print("Versuche alternative Extraktion...")
        # Alternative: Suche nach divs mit bestimmten Inhalten
        product_items = find_product_divs_by_content(listing_container)

    print(f"Verarbeite {len(product_items)} Produkt-Items...")

    seen_mpns = set()

    for idx, item in enumerate(product_items):
        try:
            product = extract_single_product(item, idx)

            # Duplikate vermeiden
            mpn = product.get("MPN", "")
            if mpn and mpn in seen_mpns:
                continue
            if mpn:
                seen_mpns.add(mpn)

            products.append(product)
        except Exception as e:
            print(f"Fehler beim Extrahieren von Produkt {idx}: {e}")
            continue

    return products


def find_product_divs_by_content(container):
    """
    Fallback: Findet Produkt-DIVs anhand von Inhalt.
    """
    products = []
    for div in container.find_all("div"):
        text = div.get_text(" ", strip=True)
        # Ein Produkt sollte mindestens diese Informationen enthalten
        if "Artikelnummer:" in text and ("Preis" in text or "€" in text):
            products.append(div)
    return products


def extract_single_product(item, idx: int) -> dict:
    """
    Extrahiert Daten aus einem einzelnen Produkt-Item.
    """
    # MPN / Artikelnummer
    mpn = ""
    mpn_elem = item.find(string=lambda t: t and "Artikelnummer:" in t)
    if mpn_elem:
        mpn_text = mpn_elem.strip()
        if ":" in mpn_text:
            mpn = mpn_text.split(":", 1)[1].strip()

    # Alternative: Suche nach data-Attributen
    if not mpn:
        mpn_attr = item.get("data-article-number") or item.get("data-mpn")
        if mpn_attr:
            mpn = mpn_attr

    # Produktname
    product_name = ""
    # Suche nach h2, h3, oder class mit "title", "name"
    name_elem = (item.find("h2") or
                 item.find("h3") or
                 item.find(class_=lambda x: x and ("title" in x.lower() or "name" in x.lower())))
    if name_elem:
        product_name = name_elem.get_text(strip=True)

    # Fallback: Erste Zeile von stripped_strings
    if not product_name:
        lines = list(item.stripped_strings)
        if lines:
            product_name = lines[0]

    # Preis
    price = ""
    price_elem = (item.find(class_=lambda x: x and "price" in x.lower()) or
                  item.find(string=lambda t: t and "€" in t))
    if price_elem:
        if isinstance(price_elem, str):
            price = price_elem.strip()
        else:
            price = price_elem.get_text(strip=True)
        # Bereinige Preis
        price = price.replace("Unser Preis", "").replace(":", "").strip()

    # Hersteller / Brand
    brand = ""
    brand_elem = item.find(string=lambda t: t and "Hersteller:" in t)
    if brand_elem:
        brand_text = brand_elem.strip()
        if ":" in brand_text:
            brand = brand_text.split(":", 1)[1].strip()

    # EAN
    ean = ""
    ean_elem = item.find(string=lambda t: t and "EAN" in t)
    if ean_elem:
        ean_text = ean_elem.strip()
        if ":" in ean_text:
            ean = ean_text.split(":", 1)[1].strip()

    # Bild
    image_url = ""
    img_elem = item.find("img")
    if img_elem:
        image_url = (img_elem.get("data-src") or
                     img_elem.get("src") or
                     img_elem.get("data-lazy-src") or "")

    # Verfügbarkeit
    availability = ""
    avail_elem = item.find(string=lambda t: t and "Auf Lager" in t)
    if avail_elem:
        availability = "Auf Lager"
    else:
        # Suche nach anderen Verfügbarkeitsinformationen
        avail_check = item.find(class_=lambda x: x and "stock" in x.lower())
        if avail_check:
            availability = avail_check.get_text(strip=True)

    # Produktbeschreibung - sammle technische Details
    description_parts = []
    skip_keywords = ["Artikelnummer", "Unser Preis", "Hersteller", "EAN", "Zustand", "Verkauft von"]

    for line in item.stripped_strings:
        line = line.strip()
        # Überspringe Labels und bereits extrahierte Felder
        if any(keyword in line for keyword in skip_keywords):
            continue
        # Nur Zeilen mit Doppelpunkt (technische Specs)
        if ":" in line and len(line) > 3:
            description_parts.append(line)

    description = " | ".join(description_parts[:10])  # Max 10 Eigenschaften

    return {
        "MPN": mpn,
        "SKU": mpn,  # SKU = MPN bei autodoc
        "Product Name": product_name,
        "Brand Name": brand,
        "EAN": ean,
        "Product Description": description,
        "Price": price,
        "Image": image_url,
        "Availability": availability,
    }


def write_csv(products: list, filename: str = "produkte_suche.csv", description_length: int = 10) -> None:
    """
    Schreibt die Produktliste in eine CSV Datei.

    Args:
        description_length: Anzahl der Zeichen für die Beschreibung (Standard: 10)
                           Wenn Sie Wörter meinen, ändern Sie dies entsprechend.
    """
    fieldnames = [
        "MPN",
        "SKU",
        "Produkt Name",
        "Brand Name",
        "Produkt Beschreibung",
        "Preis",
        "Image",
        "Verfuegbarkeit",
    ]

    with open(filename, "w", newline="", encoding="utf-utf-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=";")
        writer.writeheader()

        for p in products:
            # Beschreibung verkürzen
            desc = p.get("Product Description", "")
            # OPTION 1: Auf 10 Zeichen verkürzen
            short_desc = desc[:description_length] if desc else ""

            # OPTION 2: Auf 10 Wörter verkürzen (auskommentiert)
            # words = desc.split()[:description_length]
            # short_desc = " ".join(words)

            writer.writerow({
                "MPN": p.get("MPN", ""),
                "SKU": p.get("SKU", ""),
                "Produkt Name": p.get("Product Name", ""),
                "Brand Name": p.get("Brand Name", ""),
                "Produkt Beschreibung": short_desc,
                "Preis": p.get("Price", ""),
                "Image": p.get("Image", ""),
                "Verfuegbarkeit": p.get("Availability", ""),
            })


if __name__ == "__main__":
    all_products = []

    for url in TARGET_URLS:
        try:
            print(f"\n{'='*60}")
            print(f"Verarbeite URL: {url}")
            print(f"{'='*60}\n")

            soup = fetch_and_save_html(TOKEN, url)
            products = extract_products_from_listing(soup)

            print(f"\n✓ Gefundene Produkte: {len(products)}")

            # Zeige ersten Eintrag zur Kontrolle
            if products:
                print("\nBeispiel erstes Produkt:")
                for key, value in products[0].items():
                    print(f"  {key}: {value[:100] if isinstance(value, str) and len(value) > 100 else value}")

            all_products.extend(products)
        except Exception as e:
            print(f"❌ Fehler beim Abruf der URL {url}: {e}")
            import traceback
            traceback.print_exc()

    if all_products:
        write_csv(all_products)
        print(f"\n{'='*60}")
        print(f"✓ CSV Datei erstellt: produkte_suche.csv")
        print(f"✓ Anzahl Produkte: {len(all_products)}")
        print(f"{'='*60}")
    else:
        print("\n❌ Keine Produktdaten gefunden.")
        print("Bitte prüfen Sie die gespeicherte HTML-Datei: autodoc_raw.html")
