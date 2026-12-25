# Tickets scannen als leveranciersfactuur

Voegt een knop **Scan** toe waarmee je vanuit de Odoo-app (of de browser op een
telefoon of tablet) een kassaticket of factuur fotografeert en meteen als
conceptfactuur inleest.

## Gebruik

1. Open **Boekhouding** op je telefoon.
2. Tik op **Scan** op de kaart van het dagboek Leveranciersfacturen. De camera
   opent meteen.
3. Neem de foto. Bestaat het ticket uit meerdere delen, tik dan op
   **Pagina toevoegen** en neem een volgende foto.
4. Tik op **Factuur aanmaken**. Alle pagina's komen als één pdf in één
   conceptfactuur terecht, die meteen opent.

Dezelfde knop staat ook in de lijst met leveranciersfacturen, onder het menu
met de drie puntjes naast **Nieuw**.

## Werking

- De knop is enkel zichtbaar op een telefoon, tablet of smal scherm. Op een pc
  blijft **Upload** de aangewezen weg.
- Foto's worden in de browser verkleind (langste zijde 2000 px) voor ze
  verstuurd worden, zodat het ook op een mobiele verbinding vlot gaat.
- De server voegt de foto's samen tot één pdf en maakt de factuur aan via
  dezelfde weg als de knop **Upload**. Is automatische digitalisering (OCR)
  actief, dan wordt de scan dus op dezelfde manier uitgelezen.
- Een scan bevat hoogstens 30 pagina's.

## Installatie

Installeer de module `account_bill_scan` via **Apps**. Er is geen verdere
configuratie nodig.

## Tests

```bash
odoo-bin -d <database> -i account_bill_scan --test-tags /account_bill_scan --stop-after-init
```
