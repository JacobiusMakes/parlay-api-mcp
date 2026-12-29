# Which NHL games are on tonight in Canada?

[Français – Quels matchs de la LNH ce soir ?](#quels-matchs-de-la-lnh-ce-soir) · [Python](#python)

Ask for the Vancouver Canucks on December 28 and a date filter can quietly drop the game you wanted. The [public NHL preview](https://parlay-api.com/v1/try/icehockey_nhl/odds) returned Kings at Canucks with a scheduled start of **December 29 at 02:40 UTC**. In Vancouver that was **December 28 at 7:40 pm**.

Seeing 6:40 pm instead? Check your time zone data. [British Columbia changed its clocks in 2026](https://news.gov.bc.ca/releases/2026AG0013-000209). Vancouver stayed at UTC−7 in December, two hours behind Toronto. [IANA release 2026b](https://www.iana.org/time-zones/releases/2026b) includes the change. Recalculate the overlap for other dates.

In this five-game sample, filtering for December 28 in UTC kept just Vegas at Minnesota. Converting the starts first put all five on December 28 in both cities. A request for **6 pm to just before 10 pm local time** gives two different answers.

| Away at home | Toronto, Dec 28 | Vancouver, Dec 28 |
| --- | --- | --- |
| Vegas at Minnesota | 2:10 pm | 12:10 pm |
| Detroit at Buffalo | **7:08 pm** | 5:08 pm |
| Tampa Bay at Carolina | **7:08 pm** | 5:08 pm |
| Nashville at Florida | **7:10 pm** | 5:10 pm |
| Los Angeles at Vancouver | **9:40 pm** | **7:40 pm** |

The preview was captured December 28, 2026 at 17:33 UTC. It shows up to five events. The example uses scheduled starts and says nothing about actual puck drop or availability at a particular book.

### Try it with your assistant

[Connect the hosted MCP server](https://parlay-api.com/mcp?utm_source=github&utm_medium=assistant_guide&utm_campaign=nhl_local_ca&utm_content=connect). Configure your key privately in your client. The following request uses credits. Use current IANA time zones in your client. For a free check, use the [saved times below](#python) without connecting.

> Call parlayapi_get_odds once for icehockey_nhl, h2h, region us, American odds. Leave the UTC date filter empty. Show the date and time zone you're using for tonight. Convert each reported start to America/Vancouver, then keep starts from 18:00 up to but excluding 22:00 on that local date. Show both teams, UTC start, local start and one book’s paired prices with the market timestamp when available. Flag missing times, missing sides and partial pages. If more results exist, ask before spending another credit. Never infer that a missing game was cancelled.

The region selects the odds feed. Your clock selects the games. The US example makes no claim about local book access. For the price calculation, [try the Canadian NHL example](https://parlay-api.com/tools/nhl-odds-canada?utm_source=github&utm_medium=assistant_guide&utm_campaign=nhl_local_ca&utm_content=paired_prices).

### Would my schedule fit Free?

A dashboard that checks one NHL moneyline board across one region every five minutes for four hours uses 48 requests a night. At one credit each, 20 nights cost **960 credits**. If both cities need 6–10 pm coverage, reuse identical requests during the overlap. The combined window runs from 6 pm to midnight Toronto time in December 2026, or **1,440 credits** over 20 nights. Every ten minutes brings it down to **720**. Each local schedule stops before 10 pm. Extra pages, retries and other usage can add cost.

[Start with Free for 720 or 960 credits](https://parlay-api.com/signup?utm_source=github&utm_medium=assistant_guide&utm_campaign=nhl_local_ca&utm_content=free) · [Choose monthly Starter for 1,440](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=assistant_guide&utm_campaign=nhl_local_ca&utm_content=starter) · [Current plans](https://parlay-api.com/pricing?utm_source=github&utm_medium=assistant_guide&utm_campaign=nhl_local_ca&utm_content=pricing)

## Quels matchs de la LNH ce soir?

À Montréal, le match des Kings contre les Canucks était prévu le **28 décembre à 21 h 40**. Dans les données, il portait la date du **29 décembre à 2 h 40 UTC**. En filtrant d’abord sur le 28 en UTC, on perd ce match et trois autres.

À Vancouver, il était **19 h 40**. Si votre outil indique 18 h 40, vérifiez ses données de fuseaux horaires. [La Colombie-Britannique a changé ses règles en 2026](https://news.gov.bc.ca/releases/2026AG0013-000209). Vancouver est restée à UTC−7 en décembre, soit deux heures de moins que Montréal. Recalculez le décalage pour les autres dates.

Dans [l’aperçu de la LNH](https://parlay-api.com/v1/try/icehockey_nhl/odds) relevé le 28 décembre 2026 à 17 h 33 UTC, **quatre matchs sur cinq** commençaient entre 18 h et 22 h, heure de Montréal. À Vancouver, seul le match des Canucks entrait dans cette plage. Le tableau ci-dessus donne les heures prévues. Montréal et Toronto avaient la même heure ce jour-là. L’aperçu est limité à cinq matchs.

### À copier dans votre assistant

[Connectez le serveur MCP hébergé](https://parlay-api.com/mcp?utm_source=github&utm_medium=assistant_guide&utm_campaign=lnh_locale_ca&utm_content=connect) et gardez la clé dans les paramètres privés du client. La requête consomme des crédits. Pour tester gratuitement le calcul des heures, utilisez [l’exemple Python](#python).

> Appelle parlayapi_get_odds une seule fois pour icehockey_nhl, marché h2h, région us, cotes américaines. Laisse vide le filtre de date UTC. Précise la date locale retenue pour ce soir. Convertis les heures de début fournies à l’heure de Montréal (America/Toronto). Garde les matchs prévus de 18 h inclusivement à 22 h exclusivement à cette date. Pour chaque match, affiche les équipes, les heures UTC et locale, les deux cotes d’un même opérateur et l’heure du relevé du marché si elle est disponible. Signale les heures ou les cotes manquantes et toute réponse partielle. Demande mon accord avant de consulter une page supplémentaire. Un match absent peut simplement ne pas figurer dans la réponse.

La région choisit les sources de cotes. Le fuseau horaire détermine les matchs à afficher. Cet exemple utilise la région américaine et ne garantit pas l’accès à un opérateur au Québec. [Calculer les probabilités à partir de deux cotes de la LNH](https://parlay-api.com/tools/cotes-lnh?utm_source=github&utm_medium=assistant_guide&utm_campaign=lnh_locale_ca&utm_content=paired_prices).

### Quel forfait pour 20 soirs de hockey ?

Pour un seul marché et une seule région, une requête toutes les cinq minutes de 18 h à 22 h, sans inclure 22 h, revient à **960 crédits** sur 20 soirs. Pour suivre Montréal et Vancouver, on peut partager les requêtes identiques pendant les deux heures communes en décembre 2026. Les six heures de suivi coûtent alors **1 440 crédits**. En passant à dix minutes entre les relevés, on descend à **720 crédits**. Prévoyez une marge pour les pages supplémentaires, les nouvelles tentatives et vos autres requêtes.

[Combien de crédits coûtent les pages suivantes ?](odds-page-cost.md#lnh) Vérifiez le total avant de choisir votre forfait.

[Choisir Free pour 720 ou 960 crédits](https://parlay-api.com/signup?utm_source=github&utm_medium=assistant_guide&utm_campaign=lnh_locale_ca&utm_content=free) · [Choisir Starter au mois pour 1 440 crédits](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=assistant_guide&utm_campaign=lnh_locale_ca&utm_content=starter) · [Tarifs en vigueur](https://parlay-api.com/pricing?utm_source=github&utm_medium=assistant_guide&utm_campaign=lnh_locale_ca&utm_content=pricing)

[Combien de soirs de hockey reste-t-il avec 100 crédits ?](remaining-credits.md#québec) Vérifiez le solde avant de relancer le suivi.

## Python

Python 3.9+ with IANA time zone data 2026b or newer. Run offline using the five saved starts. The first two lines of output should show 4 and 1 games.

Python 3.9 ou plus récent avec les données de fuseaux horaires IANA 2026b ou ultérieures. Les cinq horaires sont inclus. Le résultat attendu est de 4 matchs à Montréal et 1 à Vancouver.

```python
from datetime import datetime
from zoneinfo import ZoneInfo

starts = [
    "2026-12-28T19:10:00Z",
    "2026-12-29T00:08:00Z",
    "2026-12-29T00:08:00Z",
    "2026-12-29T00:10:00Z",
    "2026-12-29T02:40:00Z",
]

def evening(stamps, zone, day):
    local = ZoneInfo(zone)
    kept = []
    for stamp in stamps:
        start = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        if start.tzinfo is None:
            raise ValueError("Missing UTC offset")
        here = start.astimezone(local)
        if here.date().isoformat() == day and 18 <= here.hour < 22:
            kept.append(here.strftime("%H:%M"))
    return kept

if evening([starts[-1]], "America/Vancouver", "2026-12-28") != ["19:40"]:
    raise ValueError("Check IANA data for Vancouver (2026b+)")

for city in ("America/Toronto", "America/Vancouver"):
    times = evening(starts, city, "2026-12-28")
    print(city, len(times), times)
```

## Arguments

```json
{
  "sport_key": "icehockey_nhl",
  "markets": "h2h",
  "regions": "us",
  "odds_format": "american"
}
```
