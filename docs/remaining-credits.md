# Why did my NBA props check stop with one credit left?

You set a limit of 25 rows and your assistant comes back with three players. An additional billed read costs three credits. [The hosted tool](first-board-check.md#how-much-does-one-hosted-props-question-cost) can make several reads per question or reuse a previous result. Starting with 1,000 credits and no other usage, 333 billed pages use 999. The last credit cannot cover page 334.

**Already have a key?** [Check usage and billing](https://parlay-api.com/dashboard/billing). Before increasing the budget, check which job spent it. A 403 alone does not tell you. If the error says `OUT_OF_USAGE_CREDITS`, pause the job and check the reported reset time when supplied. A 429 is a rate limit. Observe the retry delay and skip the refresh if it will miss your deadline.

[Português](#brasil) · [Español](#españa) · [Français](#québec)

## How many full checks can I still run?

Suppose your NBA page checks a moneyline once and makes two billed player props reads at each refresh. Budget one credit for the standard one-market, one-region odds request and six for the props. A balance of 100 credits covers **14 complete refreshes**, with two credits left. Reserve 30 for another job and you can finish **10**.

Save this as `usage.py` on your own machine. Run `python3 -I usage.py` with Python 3.10 or later. The default uses fictional data offline, even if a key is present. Set the three numbers at the top for your own next refresh.

```python
import http.client
import json
import os
import sys

odds_credits = 1    # total billable game odds cost per refresh
props_pages = 2     # all billable player props pages per refresh
reserve = 30        # credits set aside for other work this period

def read_usage():
    local = os.environ.get("PARLAYAPI_KEY", "").strip()
    dashboard = os.environ.get("PARLAY_API_KEY", "").strip()
    if local and dashboard and local != dashboard:
        raise SystemExit("PARLAYAPI_KEY and PARLAY_API_KEY differ. Keep only the intended key.")
    key = local or dashboard
    if not key:
        raise SystemExit("Set PARLAYAPI_KEY or PARLAY_API_KEY privately first.")
    conn = http.client.HTTPSConnection("parlay-api.com", timeout=10)
    try:
        conn.request("GET", "/v1/usage?by_endpoint=true",
                     headers={"X-API-Key": key})
        r = conn.getresponse()
        if r.status != 200:
            raise SystemExit(f"Usage unavailable (HTTP {r.status}). Stop.")
        return json.loads(r.read())
    except (ValueError, OSError, http.client.HTTPException):
        raise SystemExit("No usable response. Stop.") from None
    finally:
        conn.close()

if sys.argv[1:] == ["--usage"]:
    data = read_usage()
elif not sys.argv[1:]:
    print("Offline example")
    data = {"credits_remaining": 100, "by_endpoint": [
        {"endpoint": "props:basketball_nba", "credits": 750},
        {"endpoint": "odds:basketball_nba", "credits": 150}]}
else:
    raise SystemExit("Run without flags or use --usage.")

left = data.get("credits_remaining") if isinstance(data, dict) else None
if any(type(v) is not int or v < 0
       for v in (left, reserve, odds_credits, props_pages)):
    raise SystemExit("Unknown balance or invalid budget.")
cost = odds_credits + 3 * props_pages
if not cost:
    raise SystemExit("Specify at least one billed request.")
print("Credits left:", left, "Cost per refresh:", cost)
print("Full refreshes after reserve:", max(0, left - reserve) // cost)

rows = data.get("by_endpoint")
for name in ("props:basketball_nba", "odds:basketball_nba",
             "odds:soccer_spain_la_liga", "odds:icehockey_nhl"):
    amounts = [r.get("credits") for r in rows
               if isinstance(r, dict) and r.get("endpoint") == name
               ] if isinstance(rows, list) and not data.get("by_endpoint_note") else []
    valid = len(amounts) == 1 and type(amounts[0]) is int and amounts[0] >= 0
    print(name, amounts[0] if valid else "unknown")
```

**Which account am I checking?** Say you run NBA odds with one account and check the balance on another. The number of refreshes left could look perfectly reasonable for the wrong job. Use the same private terminal environment for both steps. An editor’s private settings may be separate.

This balance check accepts either `PARLAYAPI_KEY` or `PARLAY_API_KEY`. If both are set to different keys, it stops before sending anything. For the [metered NBA example](first-board-check.md#make-one-metered-request), keep just `PARLAYAPI_KEY` set to the account you want to use. Never paste a key into chat.

**Optional account check.** Run `python3 -I usage.py --usage`. This makes one authenticated usage request. It never requests odds, follows a redirect or opens checkout. Keep the raw response out of chat. It can include an email address and a key fingerprint. The example prints only budget figures and four selected totals.

The breakdown groups spending by endpoint for the current period. The 750 in the sample is credits spent across NBA props. You cannot tell which player, assistant or filter used them. A missing row stays unknown. Other endpoints and adjustments can affect the balance. Plan for the pages your client actually fetches, including any extra searches and billed retries. Check again when the schedule or usage changes.

## Size the next month

For 20 evenings of four hours each, start at the top of the hour and stop before the end of each window. One moneyline request and two billed props reads cost seven credits together. Assume the full allowance is available, without other calls or retries.

| Interval | Full refreshes | Credits | Smallest monthly allowance that fits |
| --- | ---: | ---: | --- |
| Every hour | 80 | 560 | [Free · 1,000](https://parlay-api.com/signup?utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_balance_nba&utm_content=free) |
| Every five minutes | 960 | 6,720 | [Starter · 20,000](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_balance_nba&utm_content=starter) |
| Every minute | 4,800 | 33,600 | [Pro · 100,000](https://parlay-api.com/signup?tier=pro&billing_interval=month&utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_balance_nba&utm_content=pro) |

These links are for new accounts. Existing customers can [review their current plan](https://parlay-api.com/dashboard/billing). Check [prices and access](https://parlay-api.com/pricing?utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_balance_nba&utm_content=price) and [request costs](https://parlay-api.com/v1/meta/credit-costs?utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_balance_nba&utm_content=cost) separately. A larger allowance does not establish that your book offers a particular selection.

## Brasil

**Por que a consulta parou com um crédito no saldo?** Cada leitura cobrada de odds de jogadores custa três créditos. Se o painel consulta uma vez as odds do vencedor da partida da NBA em uma região e faz duas leituras cobradas de apostas em jogadores, cada atualização consome sete créditos. Com saldo de 100 e reserva de 30, cabem dez atualizações completas.

Para 20 noites de quatro horas, uma atualização por hora usa 560 créditos no [Free](https://parlay-api.com/signup?utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_saldo_nba_br&utm_content=free). A cada cinco minutos, são 6.720 no [Starter mensal](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_saldo_nba_br&utm_content=starter). Confira [o exemplo de pontos de um jogador](pontos-nba.md). Se já tem uma conta, [consulte seu saldo](https://parlay-api.com/dashboard/billing).

Com o [MCP hospedado](first-board-check.md#how-much-does-one-hosted-props-question-cost), filtrar por time ou data pode exigir até três leituras. Mesmo com `limit=1`, confira `credits_charged` e o consumo da conta antes de repetir a consulta.

## España

**¿Cuántas consultas de LaLiga quedan?** Para una región y un único mercado 1X2, presupuesta un crédito por consulta estándar. En el ejemplo de Python usa `odds_credits = 1` y `props_pages = 0`. Con 100 créditos y 30 de reserva te quedan 70 consultas.

Con cuatro horas de seguimiento durante 20 días, cada cinco minutos consumes 960 créditos y cabes en [Free](https://parlay-api.com/signup?utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_saldo_laliga&utm_content=free). Cada minuto consumes 4.800 y cabes en [Starter mensual](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_saldo_laliga&utm_content=starter). Suma cualquier petición adicional que se facture. [Comprueba cómo se trata el empate](cuotas-laliga.md). Si ya tienes cuenta, [revisa tu consumo](https://parlay-api.com/dashboard/billing).

Si también consultas apuestas de jugadores por equipo o fecha en el [MCP alojado](first-board-check.md#how-much-does-one-hosted-props-question-cost), una respuesta de una fila puede requerir hasta tres lecturas. Revisa `credits_charged` y el consumo de tu cuenta antes de programar las consultas.

## Québec

**Combien de soirs de hockey reste-t-il avec 100 crédits ?** Une requête standard pour le vainqueur du match dans une seule région coûte un crédit. Dans le code, utilisez `odds_credits = 1` et `props_pages = 0`. Après une réserve de 30 crédits, il reste 70 requêtes. À raison de 48 par soir, vous pouvez couvrir une soirée complète et faire 22 autres requêtes.

Pour 20 soirs de quatre heures, une requête toutes les cinq minutes utilise 960 crédits avec [Free](https://parlay-api.com/signup?utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_solde_lnh&utm_content=free). Chaque minute, il en faut 4 800 avec [Starter par mois](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=mcp_guide&utm_campaign=mcp_solde_lnh&utm_content=starter). Ajoutez les autres requêtes facturées. [Vérifiez les heures locales des matchs](nhl-canada.md#quels-matchs-de-la-lnh-ce-soir). Vous avez déjà un compte ? [Consultez votre solde](https://parlay-api.com/dashboard/billing).

Si vous suivez aussi les points des joueurs des Raptors, le [serveur MCP hébergé](first-board-check.md#how-much-does-one-hosted-props-question-cost) peut effectuer jusqu’à trois lectures pour une seule ligne quand vous filtrez par équipe ou par date. Vérifiez `credits_charged` et le solde de votre compte avant de relancer la requête.
