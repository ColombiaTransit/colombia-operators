# colombia-operators

Lijst van busvervoerders in Colombia, opgebouwd uit de websites van de terminales de
transporte. Doel: per terminal vastleggen welke vervoerders er rijden (met telefoon,
website en bestemmingen), en die lijst daarna vergelijken met de vervoerders in Pinbus
en redBus. Wat daar niet in zit, zijn kandidaten voor eigen bronnen of feeds.

Terminals komen uit [colombia-stops](https://github.com/mvanlaar/colombia-stops)
(`stop_id`, bv. `CO002236` = Terminal de Montería).

## Bestanden

| Bestand | Inhoud |
|---|---|
| `data/terminals.csv` | per terminal: website, pagina met de vervoerderslijst, status, datum van controle, opmerkingen |
| `raw/<stop_id>.csv` | de lijst zoals de terminal hem publiceert: `source_name`, `phone`, `website`, `destinations`, `notes`. Namen ongewijzigd overgenomen |
| `raw/MEDELLIN.csv` | Terminales Medellín publiceert één lijst voor Norte (`CO001433`) en Sur (`CO001432`) samen |
| `raw/departures/<stop_id>.csv` | vertrektijden per bestemming en vervoerder, als de terminal die publiceert |
| `data/operators.csv` | schone lijst van vervoerders die niet op redBus of Pinbus staan (`scripts/operators.py`), met kolommen `gtfs_*` |
| `data/feeds.csv` | welke vervoerders een feed hebben in [colombia-intercity-gtfs](https://github.com/ColombiaTransit/colombia-intercity-gtfs): `key` (uit `data/xref.csv`), `slug`, `status` (`timetable` = feed gepubliceerd, `routes-only` = alleen routes, `no-info` = website bekeken, geen dienstregeling, `scraper-todo` = online ticketverkoop, scraper nog te bouwen, `via-redbus` = verkoopt volgens eigen bericht via redBus, nog niet in de redBus-data; bij de volgende redBus-run nakijken, `duplicate` = zelfde vervoerder als een andere sleutel, zie bron), bron, datum |

Status in `terminals.csv`:
- `klaar`: lijst uitgelezen;
- `gedeeltelijk`: lijst uitgelezen, maar nog niet compleet of niet per terminal;
- `todo`: lijst bestaat (waarschijnlijk), nog niet uitgelezen (meestal JavaScript-sites);
- `geen_lijst`: de site noemt geen vervoerders;
- `geblokkeerd` / `onbereikbaar`: site niet op te halen; met de browser nog proberen;
- `niet_in_gebruik`: terminal nog niet in bedrijf.

## Werkwijze

1. Terminal voor terminal de site uitlezen naar `raw/<stop_id>.csv`.
2. Namen normaliseren naar één vervoerder (`data/operators.csv`, met aliassen): "Brasilia",
   "Expreso Brasilia S.A." en "EXPRESO BRASILIA" worden één `operator_id`.
3. Koppelen aan de maatschappijen in gtfs-pinbus (`operators`) en gtfs-redbus.
4. Overzicht van vervoerders die in geen van beide voorkomen.

Stand 30-11-2026: de 37 terminals met een website in colombia-stops zijn één keer bekeken.

## Cross-reference (redBus + Pinbus)

- `ref/redbus_operators.csv`: operators.csv uit gtfs-redbus (release data-latest)
- `ref/pinbus_operators.csv`: namen uit pinbus.db (operators, agencies, trips, landing_route_operators)
- `data/xref_overrides.csv`: handmatige correcties op naam-matches (lege agency = geen match)
- `scripts/xref.py`: maakt `data/xref.csv`; kolom `in_neither=1` = niet bij redBus én niet bij Pinbus
