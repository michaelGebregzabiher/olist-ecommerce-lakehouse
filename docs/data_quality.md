# Datenqualitätsbefunde

Befunde aus der Qualitätsprüfung der Quelltabellen im Dev-Katalog
`dev_olistcatalog.source`. Die Zahlen stammen aus dem bereitgestellten Lauf
von `notebooks/source_tables_quality_checks.py` vom 10.12.2026.

Reproduktion:

```bash
python notebooks/source_tables_quality_checks.py
python scripts/run_sql.py sql/03_profiling.sql
```

## Overview

| ID | Table | Finding | Handled in | Status |
|---|---|---|---|---|
| DQ-01 | geolocation | 219,500 of 791,634 rows (27.7%) are fully duplicated | Silver | open |
| DQ-02 | orders | Missing timestamps: approved 27, carrier 363, customer 609 | Silver / Gold | open |
| DQ-03 | products | 186 nulls in category, name length, description length, and photo count; 1 null in each dimension column | Silver | open |
| DQ-04 | reviews | Free text contains line breaks; reading without `multiLine` and `escape` gives smaller number of rows  Source layer | resolved |
| DQ-05 | reviews | Comment title 88.4% and comment message 58.9% empty or null | none | accepted |
| DQ-06 | order_items, payments | 22,750 items and 20,910 payments for 19,995 orders | Silver / Gold | open |
| DQ-07 | customers, sellers, geolocation | ZIP prefixes are stored as `string`; leading-zero preservation and five-character formatting is checked | source table | resolved |
| DQ-08 | reviews | Uniqueness of `review_id` is not yet checked | Silver | open |
| DQ-09 | customers | Relation of `customer_id` to `customer_unique_id` is not yet checked | Gold | open |
| DQ-10 | products, category_translation | Categories without English translations are not yet checked | Silver | open |

## Details

### DQ-01 geolocation: doppelte Zeilen
- **Nachweis:** `source_tables_quality_checks.py`: 219.500 vollständig duplizierte Zeilen von 791.634 (27,7 %).
- **Auswirkung:** Joins über das PLZ-Präfix können Kunden- und Verkäuferzeilen vervielfachen. (custmer and seller rows will be impacted )
- **Zu prüfen:** `sql/03_profiling.sql`, Abfrage 3 (Zeilen je PLZ-Präfix).
- **Entscheidung:** Eine Zeile je PLZ-Präfix in Silver; Breiten- und Längengrad mitteln(average of latitude and longitude). wird aber von Business Perspektive mit den Fachbereichen geforscht.

### DQ-02 orders: fehlende Zeitstempel
- **Nachweis:** `source_tables_quality_checks.py`: `order_approved_at` hat 27 NULL-Werte (0,1 %), `order_delivered_carrier_date` 363 (1,8 %) und `order_delivered_customer_date` 609 (3,0 %).
- **auf Deutsch** DQ-02	orders	Fehlende Zeitstempel: genehmigt 27, an Versanddienstleister übergeben 363, an Kunden geliefert 609	Silver / Gold	offen.
- **Hypothese (nicht verifiziert):** Betroffen sind möglicherweise stornierte, nicht verfügbare oder noch nicht versandte beziehungsweise zugestellte Bestellungen.
- **Zu prüfen:** `sql/03_profiling.sql`, Abfrage 1 (fehlende Lieferdaten nach `order_status`).
- **Entscheidung:** Lieferzeit-KPIs nur für Bestellungen mit Status `delivered` berechnen.

### DQ-03 products: fehlende Attribute
- **Nachweis:** Je 186 NULL-Werte in `product_category_name`, `product_name_lenght`, `product_description_lenght` und `product_photos_qty`; je 1 NULL-Wert in `product_weight_g`, `product_length_cm`, `product_height_cm` und `product_width_cm`.
- **Hinweis:** Die Spaltenzählung belegt nicht, dass die 186 NULL-Werte in den vier Attributspalten dieselben Produkte betreffen.
- **Entscheidung:** Kategorie `unknown` in Silver; übrige fehlende Werte als `NULL` belassen.

### DQ-05 reviews: leere Kommentare
- **Nachweis:** `review_comment_title` enthält 17.633 NULL-Werte von 19.944 (88,4 %); `review_comment_message` enthält 11.746 (58,9 %).
- **Entscheidung:** Kommentarfelder sind optional; keine Maßnahme.

### DQ-06 order_items und payments: Kardinalität
- **Nachweis:** 22.750 Zeilen in `order_items`, 20.910 in `payments` und 19.995 in `orders`.
- **Auswirkung:** Werden beide Tabellen direkt an Bestellungen gejoint, können Zeilen vervielfacht und Umsätze doppelt gezählt werden.
- **Entscheidung:** Vor dem Join auf Bestellungen auf eine Zeile je `order_id` aggregieren.

### DQ-07 PLZ-Präfixe als Zeichenfolgen
- **Nachweis:** Die PLZ-Präfix-Spalten in `customers`, `sellers` und `geolocation` sind als `string` gespeichert und enthalten laut Profil keine NULL-Werte.
- **Zu prüfen:** Sind führende Nullen erhalten, und haben alle Präfixe fünf Stellen?
- **Entscheidung:** Falls erforderlich auf fünf Zeichen mit `lpad` auffüllen.

### DQ-08 bis DQ-10
- **Offene Prüfungen:** `sql/03_profiling.sql`, Abfragen 4, 5 und 2.

## Vorlage für einen neuen Befund

```text
### DQ-XX Tabelle: kurzer Titel
- **Nachweis:** Abfrage oder Skript, Zahlen, Datum
- **Auswirkung:** mögliche Folge für nachgelagerte Verarbeitung
- **Entscheidung:** Ebene und Regel
- **Umgesetzt in:** Funktion und Test (falls implementiert)
```

## Business Data Profiling – PROD
2.997 Wiederkehrende Kunden

1.278 Bestellungen mit mehreren Sellern

547 Bestellungen mit mehreren Reviews

23 Auffällige Lieferzeitpunkte


#Note zu den Teimstamp dtype in dieser Dataset:
Die Zeitstempel stennen aus der CSV als brasilianische Lokalzeiten ohne Zeitzone — cast(... AS timestamp) interpretiert sie in der Session-Zeitzone (hier UTC). Für Analyse-Zwecke ("Stunde des Tages") ist das korrekt; nur solltest du es dokumentieren, damit die Stundenverteilung nicht später als "UTC-Fehler" missverstanden wird.

"Abend" ist je nach Zeitzone eine andere Menge — Berlin-Abend = 17:00–21:00 Uhr brasilianische Zeit.