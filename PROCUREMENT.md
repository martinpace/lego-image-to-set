# Amber Cache v4 · US procurement snapshot

Observed 2026-12-28 around 12:36 Central on the [US Pick a Brick storefront](https://www.lego.com/en-us/pick-and-build/pick-a-brick). Each color selector showed a matching element ID, unit price and enabled PICK control. These are dated listing observations. Stock counts were not displayed. The owner approved one CSV validation upload on December 28, 2026. The US preview showed 13 rows, zero unavailable and $27.67. All 153 requested units and all unit prices matched the [transcribed preview](pab-preview-20261228.csv). No bag change, reservation or purchase. Availability can change. Approval is exhausted.

| Brick | LEGO color | Design | Element | Qty | USD each | USD line |
|---|---|---:|---:|---:|---:|---:|
| Brick 2x4 | Black | 3001 | [300126](https://www.lego.com/en-us/pick-and-build/pick-a-brick?query=3001&selectedElement=300126) | 15 | 0.21 | 3.15 |
| Brick 2x4 | Bright Yellow | 3001 | [300124](https://www.lego.com/en-us/pick-and-build/pick-a-brick?query=3001&selectedElement=300124) | 5 | 0.21 | 1.05 |
| Brick 2x4 | Bright Orange | 3001 | [4153827](https://www.lego.com/en-us/pick-and-build/pick-a-brick?query=3001&selectedElement=4153827) | 45 | 0.21 | 9.45 |
| Brick 2x3 | Black | 3002 | [300226](https://www.lego.com/en-us/pick-and-build/pick-a-brick?query=3002&selectedElement=300226) | 2 | 0.17 | 0.34 |
| Brick 2x3 | Bright Orange | 3002 | [4153826](https://www.lego.com/en-us/pick-and-build/pick-a-brick?query=3002&selectedElement=4153826) | 4 | 0.17 | 0.68 |
| Brick 2x3 | Medium Stone Grey | 3002 | [4211386](https://www.lego.com/en-us/pick-and-build/pick-a-brick?query=3002&selectedElement=4211386) | 3 | 0.17 | 0.51 |
| Brick 2x2 | Black | 3003 | [300326](https://www.lego.com/en-us/pick-and-build/pick-a-brick?query=3003&selectedElement=300326) | 28 | 0.13 | 3.64 |
| Brick 2x2 | Bright Yellow | 3003 | [300324](https://www.lego.com/en-us/pick-and-build/pick-a-brick?query=3003&selectedElement=300324) | 8 | 0.13 | 1.04 |
| Brick 2x2 | Bright Orange | 3003 | [4153825](https://www.lego.com/en-us/pick-and-build/pick-a-brick?query=3003&selectedElement=4153825) | 15 | 0.13 | 1.95 |
| Brick 1x2 | Black | 3004 | [300426](https://www.lego.com/en-us/pick-and-build/pick-a-brick?query=3004&selectedElement=300426) | 10 | 0.10 | 1.00 |
| Brick 2x10 | Black | 92538 | [4617860](https://www.lego.com/en-us/pick-and-build/pick-a-brick?query=3006&selectedElement=4617860) | 4 | 0.69 | 2.76 |
| Brick 1x4 | Black | 3010 | [301026](https://www.lego.com/en-us/pick-and-build/pick-a-brick?query=3010&selectedElement=301026) | 10 | 0.15 | 1.50 |
| Brick 1x4 | Bright Orange | 3010 | [4118827](https://www.lego.com/en-us/pick-and-build/pick-a-brick?query=3010&selectedElement=4118827) | 4 | 0.15 | 0.60 |

LEGO design 92538 maps to [BrickLink 3006](https://www.bricklink.com/v2/catalog/catalogitem.page?C=6&P=3006), the same nominal 2×10 family. No model or color changes. No substitutions indicated by the listings.

## Standalone US estimate

Parts $27.67, service $0.00, standard delivery $6.95, total $34.62 before tax. Assumes a single Pick a Brick category and no other merchandise, discounts or special delivery. [LEGO US shipping policy](https://www.lego.com/en-us/page/shipping-handling) gives a $14 category threshold and $35 free shipping threshold. Checkout price and destination-specific taxes remain unknown.

## Reproduce offline

Run `python3.14.exe -B -S chest.py` if build outputs are absent, then `python3.14.exe -B -S procure.py` and `python3.14.exe -B -S -m unittest`. The exporter checks the CHEST.md SHA-256, counts placements and joins the dated color mappings. This replays the snapshot without refreshing stock.

Under build/chest-v4/us-20261228 use **one** pick-a-brick file, CSV or JSON. Keep costs.csv for auditing only. LEGO's Upload List templates showed CSV elementId,quantity with CRLF and JSON array objects with string elementId and integer quantity. Both exports contain the same 13 entries within 200 distinct pieces and 5 MB. The CSV passed live validation. JSON was checked offline only. Any new upload requires fresh approval.
