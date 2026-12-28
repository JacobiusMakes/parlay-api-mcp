# My odds assistant opened a second page. Did I pay twice?

[Français · LNH](#lnh) · [Español · LaLiga](#laliga)

Your assistant checked NBA moneylines 960 times. It also opened a second page 80 times. Did that fit the 1,000 credits on Free?

**It depends on how many of those 80 pages needed a fresh read.** If 40 cost one credit each and 40 cost zero, you used exactly 1,000. One more billed read tips the same workflow over the limit.

## Read one receipt

For the hosted HTTP tool `parlayapi_get_odds`, look at the result for each call. Here are two fictional excerpts from one paged answer.

```json
[{"returned": 10, "credits_charged": 1}, {"returned": 2, "credits_charged": 0, "data_age_seconds": 8}]
```

You got 12 events for one credit. The second page reused data from eight seconds earlier. That age describes the saved response. It tells you nothing about when the bookmaker last changed a price.

A later page can need a new read. Look for `more` before assuming you have every game. A fresh read can change which games fall on each page. Compare event IDs before combining results.

If you already have the replies, ask your assistant this without sharing any keys or logs.

> Use only the parlayapi_get_odds results already in this conversation. Make no calls. Show credits_charged for each invocation, including zeros. Count repeated display of the same invocation once. If any call has no valid charge, report the known subtotal and how many charges are missing. Keep event counts separate from credits.

## Reproduce it in Python

This runs offline. Change the counts to match your usage. Each row below represents one invocation, including any follow-up. The example assumes a single region, one moneyline market, one credit for a fresh read and no other usage.

```python
def usage(calls):
    known = missing = 0
    for call in calls:
        cost = call.get("credits_charged") if isinstance(call, dict) else None
        if type(cost) is int and cost >= 0:
            known += cost
        else:
            missing += 1
    return known, missing

fresh = {"credits_charged": 1}
reused = {"credits_charged": 0}
for billed in (40, 41):
    calls = [fresh] * 960 + [fresh] * billed + [reused] * (80 - billed)
    print(len(calls), usage(calls))
print(usage([fresh, reused, {}]))
```

Both months have **1,040 tool calls**. The first prints `(1000, 0)` and the second `(1001, 0)`. The last example prints `(1, 1)`, one known credit and one unknown charge. Some clients, including local versions, can omit these fields. Check [account usage](https://parlay-api.com/dashboard/billing) before relying on a subtotal.

960 scheduled checks means one a minute for two hours on eight nights. Start at the beginning of each interval. [Adjust that schedule](https://parlay-api.com/playground?sport=basketball_nba&markets=h2h&interval=1&hours=2&days=8&live=0&utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_odds_pages_en&utm_content=baseline#plan) and add any extra billed reads separately.

[Free for 1,000 credits](https://parlay-api.com/signup?utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_odds_pages_en&utm_content=free) · [Monthly Starter for 1,001 to 20,000 credits](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_odds_pages_en&utm_content=starter) · [Current plan limits](https://parlay-api.com/pricing)

## LNH

À Montréal, un relevé toutes les cinq minutes entre 18 h et 22 h, sans inclure 22 h, donne 48 relevés par soir. Sur 20 soirs, ça fait **960 crédits** pour un seul marché et une seule région à un crédit par relevé.

Votre assistant a ouvert 80 pages de plus ? Vérifiez `credits_charged` dans chaque réponse. Si 40 pages coûtent un crédit et les autres zéro, le total atteint 1 000. Avec 41 pages facturées à un crédit, il passe à 1 001. Si le champ manque, le coût reste inconnu. Prévoyez aussi les autres appels du mois.

[Comparer les cotes de la LNH](https://parlay-api.com/tools/cotes-lnh?utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_odds_pages_fr&utm_content=lesson) · [Free pour 1 000 crédits](https://parlay-api.com/signup?utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_odds_pages_fr&utm_content=free) · [Starter au mois pour 1 001 crédits](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_odds_pages_fr&utm_content=starter)

## LaLiga

Para seguir las cuotas 1X2 de Primera durante cuatro fines de semana, haz una consulta cada cinco minutos durante seis horas el sábado y otras seis el domingo. Son **576 consultas**. Con un mercado y una región a un crédito por consulta, quedan 424 créditos de los 1.000 de Free.

Si el asistente pide una segunda página cada vez, comprueba `credits_charged` en cada respuesta. Con 424 lecturas extra de un crédito y el resto a cero, agotas el cupo. Si las 576 cuestan un crédito cada una, el total sube a 1.152. Si falta el dato, deja el gasto pendiente de confirmar. Cuenta aparte los demás usos del mes.

[Preparar la consulta de LaLiga](cuotas-laliga.md) · [Practicar el 1X2](https://parlay-api.com/tools/cuotas-futbol-1x2?utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_odds_pages_es&utm_content=lesson) · [Free para 1.000 créditos](https://parlay-api.com/signup?utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_odds_pages_es&utm_content=free) · [Starter mensual para 1.152 créditos](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_odds_pages_es&utm_content=starter)
