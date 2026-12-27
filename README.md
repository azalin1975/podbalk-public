# Website van Podbalk

De publieke website van Podbalk: <https://azalin1975.github.io/podbalk-public/>

De site is gemaakt met Jekyll en Bootstrap 5.3.8 en wordt door GitHub Pages gebouwd vanaf `main`.

| Onderdeel | Plek |
| --- | --- |
| Functies | `functies/index.html` |
| Wijzigingen per versie | `wijzigingen/index.html`, in de andere talen `changes/` |
| Bronnen | `bronnen/index.html` |
| Privacyverklaring | `privacy/index.html` |
| Downloads | `downloads/index.html` |
| Andere talen | `en/`, `de/`, `fr/` en `es/` |
| Menu en adressen per taal | `_data/pages.yml` |
| Teksten van Home, menu en footer | `_data/text/` |
| Opbouw van Home | `_includes/home.html` |
| Gegevens van het .deb-pakket | `_data/deb.yml` |
| Gegevens van de APK | `_data/apk.yml` |
| Gegevens van de Windows-app | `_data/windows.yml` |
| Tijd van de laatste wijziging | `_data/gewijzigd.yml`, gemaakt door `_gereedschap/gewijzigd.py` |
| Vormgeving | `assets/site.css` |

Houd de feiten in alle talen gelijk. De bestandsgrootte van een download staat in de downloadpagina zelf.
Installatiebestanden horen in een GitHub-release en niet in git.

Wijzig je iets aan de gegevensverwerking van de app of de site, pas dan ook de privacyverklaring aan.
Die heeft geen versienummer en geen ingangsdatum: de tijd bij "Laatst gewijzigd" gaat vanzelf mee. Het adres `/privacy/` moet hetzelfde blijven, omdat Google Play ernaar verwijst.

## Wijzigingen

- Elke nieuwe versie van een app krijgt een stukje op de pagina Wijzigingen, in alle vijf de talen, tegelijk met de download.
- Schrijf in gewone taal wat er nieuw of hersteld is voor de gebruiker, met de datum van de release in Nederlandse tijd.
  Laat techniek, commits en wijzigingen aan de website weg. De nieuwste versie staat bovenaan.
- Noem alleen versies die echt zijn uitgebracht. Google Play loopt niet gelijk met deze website.
- Zet bij een versie of onderdeel niet of het getest is, en ook geen verzoek om te laten weten of het werkt. Daarvoor staat
  één melding bovenaan Downloads. "Getest op" in de tabellen mag, als gewoon gegeven zonder versienummer.
  Dit geldt ook voor de opmerkingen bij de releases op GitHub.
- De privacypagina bevat geen versienieuws. Bovenaan staat één zin over de laatste verandering voor de gegevens van de
  lezer. Werk die bij als er andere gegevens worden gebruikt.

## Broncode en licentie

- De broncode van de apps is sinds 26 december 2026 openbaar op <https://github.com/azalin1975/podbalk>, onder GPL-3.0-or-later.
  De uitleg staat op de bronnenpagina, bij "Broncode en licentie". De naam Podbalk en het logo vallen niet onder de licentie.
- Deze website heeft zelf geen licentie. Schrijf dus niet dat de site onder de GPL valt.
- Problemen melden gaat via de meldingen van deze repo. Beveiligingsproblemen gaan privé, via de repo van de apps.

## Laatst gewijzigd

Elke pagina toont wanneer haar inhoud voor het laatst is gewijzigd, in Nederlandse tijd. Dat staat bovenaan,
onder de titel en de inleiding en vóór de inhoud. Alleen op de homepage en de 404-pagina staat het in de footer. Het is de tijd per pagina, niet de bouwtijd van de site.

- Inhoud is wat de bezoeker ziet: tekst, links, afbeeldingen, titel en omschrijving. Teksten en downloadgegevens uit `_data`
  tellen dus mee. Menu, footer, opmaak en de tijd zelf tellen niet mee. De plek van de tijd telt wel mee.
- Zet na het klonen één keer de git-hooks aan: `git config core.hooksPath _gereedschap/hooks`. Daarna werkt elke commit
  de tijden zelf bij. Een push gaat niet door als een van de twee controles hieronder faalt.
- Draai vóór elke push `python3 _gereedschap/gewijzigd.py --controleer` en `python3 _gereedschap/gewijzigd.py --geschiedenis`,
  en push pas als beide slagen. De hook doet dat vanzelf. Een fout op GitHub stuurt de eigenaar van de repo een e-mail.
- Zet op een nieuwe pagina `{% include gewijzigd.html %}` onder de titel en de inleiding. De controle faalt als de tijd
  ontbreekt of ergens anders staat.
- GitHub controleert elke push naar een branch ook, voor wie de hooks niet gebruikt of in de browser wijzigt.
- Zonder hooks: voer `python3 _gereedschap/gewijzigd.py` uit voor je commit. Wijzig `_data/gewijzigd.yml` niet met de hand.
- `python3 _gereedschap/gewijzigd.py --geschiedenis` vergelijkt alle tijden met de git-geschiedenis.

Nodig zijn Python 3.12 of nieuwer, Jinja2 en PyYAML.

Podbalk is geen product van Apple. AirPods is een handelsmerk van Apple Inc.
