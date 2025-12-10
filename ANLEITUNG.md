# Autodoc.de Scraper - Anleitung

## Problem behoben

Ihr ursprüngliches Skript hatte folgende Probleme:
1. ❌ Keine gezielte Suche nach `div.listing-list`
2. ❌ Ungenaue Datenextraktion durch Text-Parsing
3. ❌ Falsche Zuordnung (z.B. EAN zu Brand Name)
4. ❌ Keine Fehlerbehandlung und Debugging

## Verbesserungen

✅ Gezielt`e Suche nach `div.listing-list` Container
✅ Robuste Produkt-Extraktion mit mehreren Fallback-Methoden
✅ Korrekte Feld-Zuordnungen
✅ HTML-Speicherung für Analyse
✅ Bessere Fehlerbehandlung und Logging
✅ CSV-Ausgabe nach Ihren Anforderungen

## Verwendung

### Schritt 1: HTML abrufen und analysieren

```bash
# Tragen Sie Ihren scrape.do Token ein
nano autodoc_scraper_improved.py
# Ändern Sie: TOKEN = "xxxxx" zu Ihrem echten Token

# Skript ausführen
python autodoc_scraper_improved.py
```

Das Skript wird:
- Die HTML-Seite abrufen
- Sie in `autodoc_raw.html` speichern
- Die CSV-Datei `produkte_suche.csv` erstellen

### Schritt 2: HTML-Struktur analysieren (bei Problemen)

Wenn keine oder zu wenige Produkte gefunden werden:

```bash
python analyze_html.py
```

Dieses Skript zeigt Ihnen:
- Ob `div.listing-list` vorhanden ist
- Welche Produkt-Container existieren
- Die genaue HTML-Struktur eines Produkts
- Welche CSS-Klassen verwendet werden

### Schritt 3: Anpassungen vornehmen

Basierend auf der Analyse können Sie dann:

1. **Die Selektoren anpassen** in `extract_products_from_listing()`:
   ```python
   possible_selectors = [
       {"class_": "ihre-klasse-hier"},  # Anpassen
       ...
   ]
   ```

2. **Die Beschreibungslänge ändern** in der `write_csv()` Funktion:
   ```python
   # Aktuell: 10 Zeichen
   short_desc = desc[:10]

   # Für 10 Wörter stattdessen:
   words = desc.split()[:10]
   short_desc = " ".join(words)
   ```

## CSV-Ausgabe

Die CSV enthält folgende Spalten (durch `;` getrennt):

| Spalte | Beschreibung |
|--------|--------------|
| MPN | Artikelnummer des Herstellers |
| SKU | Stock Keeping Unit (= MPN) |
| Produkt Name | Name/Titel des Produkts |
| Brand Name | Hersteller/Marke |
| Produkt Beschreibung | Technische Details (verkürzt) |
| Preis | Preis mit € |
| Image | URL zum Produktbild |
| Verfuegbarkeit | Z.B. "Auf Lager" |

## Wichtige Frage

⚠️ **Produktbeschreibung "verkürzt auf 10 Zeichen"**

Sie haben "verkürzt auf 10 Zeichen" angegeben. Das ist sehr kurz!

**Aktuell im Skript:** 10 **Zeichen** (also z.B. "Bremsschei")

**Meinten Sie vielleicht:** 10 **Wörter**?

Um dies zu ändern, editieren Sie die `write_csv()` Funktion:

```python
# OPTION 1: 10 Zeichen (aktuell aktiv)
short_desc = desc[:10]

# OPTION 2: 10 Wörter (auskommentiert)
words = desc.split()[:10]
short_desc = " ".join(words)
```

## Fehlerbehebung

### Keine Produkte gefunden

1. Prüfen Sie `autodoc_raw.html` - wurde sie korrekt abgerufen?
2. Führen Sie `python analyze_html.py` aus
3. Prüfen Sie die Konsolenausgabe auf Warnungen

### Falsche Daten extrahiert

1. Analysieren Sie die HTML-Struktur mit `analyze_html.py`
2. Passen Sie die Selektoren in `extract_single_product()` an
3. Fügen Sie Debug-Ausgaben hinzu:
   ```python
   print(f"DEBUG: MPN = {mpn}, Name = {product_name}")
   ```

### 403 Fehler bei scrape.do

- Prüfen Sie Ihren Token
- Prüfen Sie Ihr scrape.do Guthaben
- Prüfen Sie die Rate Limits

## Nächste Schritte

1. ✅ Führen Sie das verbesserte Skript aus
2. ✅ Prüfen Sie die CSV-Ausgabe
3. ✅ Bei Problemen: HTML-Analyse durchführen
4. ⚠️ Klären Sie die Beschreibungslänge (10 Zeichen vs. 10 Wörter)
5. ✅ Passen Sie das Skript bei Bedarf an

## Support

Bei Fragen oder Problemen:
1. Teilen Sie die Ausgabe von `analyze_html.py`
2. Zeigen Sie die ersten Zeilen von `autodoc_raw.html`
3. Beschreiben Sie, welche Daten fehlen oder falsch sind
