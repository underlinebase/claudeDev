"""
HTML Analyzer für autodoc.de Scraping
Dieses Skript analysiert die gespeicherte HTML-Datei und zeigt die Struktur.
"""
from bs4 import BeautifulSoup
import sys


def analyze_html_structure(html_file: str = "autodoc_raw.html"):
    """Analysiert die HTML-Struktur der autodoc-Seite."""

    try:
        with open(html_file, "r", encoding="utf-8") as f:
            html_content = f.read()
    except FileNotFoundError:
        print(f"❌ Datei {html_file} nicht gefunden!")
        print("Führen Sie zuerst autodoc_scraper_improved.py aus.")
        return

    soup = BeautifulSoup(html_content, "html.parser")

    print("="*80)
    print("HTML STRUKTUR ANALYSE")
    print("="*80)

    # 1. Suche nach listing-list
    print("\n1. HAUPT-CONTAINER:")
    print("-" * 80)
    listing_list = soup.find("div", class_="listing-list")
    if listing_list:
        print("✓ div.listing-list gefunden")
        print(f"  Anzahl direkte Kinder: {len(list(listing_list.children))}")

        # Zeige Klassen der ersten 5 Kind-Elemente
        children = [child for child in listing_list.children if child.name]
        print(f"  Anzahl HTML-Elemente: {len(children)}")

        if children:
            print("\n  Erste 5 Kind-Elemente:")
            for i, child in enumerate(children[:5]):
                classes = child.get("class", [])
                print(f"    {i+1}. <{child.name}> class=\"{' '.join(classes) if classes else 'keine'}\"")
    else:
        print("❌ div.listing-list NICHT gefunden")
        print("\n  Alternative Container suchen...")

        # Suche nach alternativen Containern
        alternatives = [
            soup.find("div", {"id": "listing-list"}),
            soup.find("div", class_=lambda x: x and "listing" in str(x)),
            soup.find("div", class_=lambda x: x and "product-list" in str(x)),
        ]

        for alt in alternatives:
            if alt:
                classes = alt.get("class", [])
                id_attr = alt.get("id", "")
                print(f"  ✓ Gefunden: <div class=\"{' '.join(classes)}\" id=\"{id_attr}\">")
                break

    # 2. Suche nach Produkt-Items
    print("\n2. PRODUKT-ITEMS:")
    print("-" * 80)

    product_selectors = [
        ("div.product-item", {"class_": "product-item"}),
        ("div.listing-item", {"class_": "listing-item"}),
        ("div.product", {"class_": "product"}),
        ("div[class*='product']", {"class_": lambda x: x and "product" in str(x).lower()}),
    ]

    found_products = []
    for selector_name, selector in product_selectors:
        items = soup.find_all("div", selector)
        if items:
            print(f"✓ {selector_name}: {len(items)} gefunden")
            if not found_products:
                found_products = items
        else:
            print(f"  {selector_name}: nicht gefunden")

    # 3. Analyse eines Beispiel-Produkts
    if found_products:
        print("\n3. BEISPIEL PRODUKT-STRUKTUR:")
        print("-" * 80)
        example = found_products[0]

        print("Äußeres HTML (erste 500 Zeichen):")
        print(str(example)[:500] + "...")

        print("\n\nText-Inhalt:")
        print(example.get_text("\n", strip=True)[:800])

        print("\n\n4. DATEN-FELDER IM PRODUKT:")
        print("-" * 80)

        # Artikelnummer
        art_nr = example.find(string=lambda t: t and "Artikelnummer" in t)
        print(f"Artikelnummer: {'✓ gefunden' if art_nr else '❌ nicht gefunden'}")
        if art_nr:
            print(f"  Text: {art_nr.strip()[:100]}")

        # Preis
        price = example.find(class_=lambda x: x and "price" in str(x).lower())
        if not price:
            price = example.find(string=lambda t: t and "€" in t)
        print(f"Preis: {'✓ gefunden' if price else '❌ nicht gefunden'}")
        if price:
            price_text = price if isinstance(price, str) else price.get_text(strip=True)
            print(f"  Text: {price_text[:100]}")

        # Hersteller
        brand = example.find(string=lambda t: t and "Hersteller" in t)
        print(f"Hersteller: {'✓ gefunden' if brand else '❌ nicht gefunden'}")
        if brand:
            print(f"  Text: {brand.strip()[:100]}")

        # Bild
        img = example.find("img")
        print(f"Bild: {'✓ gefunden' if img else '❌ nicht gefunden'}")
        if img:
            print(f"  src: {img.get('src', '')[:80]}")
            print(f"  data-src: {img.get('data-src', '')[:80]}")

        # Produktname
        title = example.find("h2") or example.find("h3")
        print(f"Titel (h2/h3): {'✓ gefunden' if title else '❌ nicht gefunden'}")
        if title:
            print(f"  Text: {title.get_text(strip=True)[:100]}")

        # Verfügbarkeit
        avail = example.find(string=lambda t: t and "Auf Lager" in t)
        print(f"Verfügbarkeit: {'✓ gefunden' if avail else '❌ nicht gefunden'}")

        # Alle Klassen im Produkt
        print("\n5. ALLE CSS-KLASSEN IM ERSTEN PRODUKT:")
        print("-" * 80)
        all_classes = set()
        for elem in example.find_all(True):
            classes = elem.get("class", [])
            all_classes.update(classes)

        for cls in sorted(all_classes)[:20]:  # Erste 20 Klassen
            print(f"  .{cls}")

        if len(all_classes) > 20:
            print(f"  ... und {len(all_classes) - 20} weitere")

    else:
        print("\n❌ Keine Produkt-Items gefunden!")
        print("\nVersuche Content-basierte Suche...")

        divs_with_artikelnummer = []
        for div in soup.find_all("div"):
            text = div.get_text(" ", strip=True)
            if "Artikelnummer:" in text and ("€" in text or "Preis" in text):
                divs_with_artikelnummer.append(div)

        print(f"DIVs mit 'Artikelnummer:' und Preis: {len(divs_with_artikelnummer)}")

        if divs_with_artikelnummer:
            print("\nBeispiel DIV:")
            example = divs_with_artikelnummer[0]
            print(str(example)[:500])

    print("\n" + "="*80)
    print("Analyse abgeschlossen!")
    print("="*80)


if __name__ == "__main__":
    html_file = sys.argv[1] if len(sys.argv) > 1 else "autodoc_raw.html"
    analyze_html_structure(html_file)
