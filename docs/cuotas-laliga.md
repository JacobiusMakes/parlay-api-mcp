# Cómo consultar las cuotas 1X2 de LaLiga con un asistente

Buscas un partido de Primera, encuentras `soccer_spain_la_liga` en el [catálogo de deportes](https://parlay-api.com/v1/sports) y al probar la liga en la demo recibes un error 400. ¿Hay que cambiar el identificador?

El 28 de diciembre de 2026 el catálogo incluía esa liga, pero la demo devolvió `demo_sport_not_supported`. El campo `available_demo_sports` de esa respuesta enumeraba las competiciones disponibles en la demo. Para Primera, conserva `soccer_spain_la_liga` en la consulta con clave. Para Segunda, el identificador es `soccer_spain_segunda_division`. Si tu asistente responde «hoy no hay partidos», pídele que te enseñe el error original.

## Antes de conectar tu cuenta

Prueba primero si tu asistente sabe leer tres cuotas. Copia este mensaje en el chat. Funciona sin herramientas ni clave.

> Usa solo estos datos de la Premier League. El orden del JSON es Everton +420, Manchester City −165 y Draw +330. El Everton juega en casa. Devuélveme una fila en orden 1, X, 2 con el nombre de cada resultado y su cuota decimal. Convierte las cuotas americanas sin redondear los valores intermedios. Calcula el margen teórico y reparte la probabilidad proporcionalmente entre los tres resultados. ¿Qué pasa con el Everton si eliminas el empate y vuelves a normalizar?

Datos de FanDuel en el [ejemplo público de la Premier League](https://parlay-api.com/v1/try/soccer_epl/odds), consultado el 28/12/2026 a las 09:58 UTC. El mercado marcaba las 09:57:34 UTC. Las cuotas del enlace cambian.

| Resultado | Equipo | Cuota decimal | Probabilidad ajustada |
| --- | --- | ---: | ---: |
| 1 | Everton | 5,20 | 18,36 % |
| X | Empate | 4,30 | 22,20 % |
| 2 | Manchester City | 1,6061 aprox. | 59,44 % |

La suma de los inversos de las cuotas es 1,0475 aproximadamente. El margen teórico es del **4,75 %**. Al quitar el empate, el Everton pasa al **23,60 %**. Esa cifra responde a otra pregunta. Si hay un ganador, ¿qué probabilidad le asigna el mercado al Everton?

[Repite la cuenta con otro partido en Python](https://github.com/JacobiusMakes/parlay-api-python/blob/main/examples/football-1x2.es.md) o [introduce las tres cuotas en la calculadora](https://jacobiusmakes.github.io/parlayapi-collections/es/cuotas-futbol/). La muestra pública ofrece hasta cinco partidos de la Premier League.

## Una consulta de LaLiga

Conecta el [servidor MCP de ParlayAPI](https://parlay-api.com/mcp) por HTTP. Configura la clave en el campo privado de autorización del cliente como token Bearer. [Instrucciones para Claude Code](../README.md#connect-a-key-privately). No pegues la clave en el chat. La consulta siguiente consume créditos.

> Llama una sola vez a parlayapi_get_odds con los parámetros de abajo. No hagas reintentos ni pidas otra página. Busca en la respuesta un partido de LaLiga con un mercado h2h completo en una sola casa. Identifica el 1 por home_team, la X por Draw y el 2 por away_team. Exige exactamente una cuota americana entera de valor absoluto igual o superior a 100 para cada uno. Muestra el ID del partido, la casa, el periodo si aparece, la hora del mercado si consta y las tres cuotas en orden 1X2. Si hay más páginas, indícalo. Si no encuentras un mercado completo, distingue entre un error, una lista vacía y datos incompletos. No sustituyas la liga ni inventes cuotas.

Copia estos parámetros junto con el mensaje.

```json
{
  "sport_key": "soccer_spain_la_liga",
  "markets": "h2h",
  "regions": "eu",
  "odds_format": "american"
}
```

El servidor HTTP puede paginar la respuesta. Si aparece `more`, aún quedan partidos por revisar. `credits_charged`, cuando aparece, indica el consumo de esa llamada.

Si solo ves dos precios, comprueba si corresponden a otro mercado, como el de clasificación para la siguiente ronda. Antes de comparar dos casas, confirma que ambas liquidan el mismo periodo. El filtro `eu` selecciona una región de la API. La oferta de una casa concreta en España puede variar.

## ¿Cuánto cuesta seguir el fin de semana?

Supón que tu aplicación consulta una liga durante seis horas cada sábado y domingo de cuatro fines de semana. Una petición estándar del mercado 1X2 para una región cuesta un crédito. En 48 horas de seguimiento, con una consulta al inicio de cada intervalo, el presupuesto queda así.

| Cada cuánto actualizas | Créditos al mes | Plan que cubre ese consumo |
| --- | ---: | --- |
| 5 minutos | 576 | [Free · 1.000 créditos](https://parlay-api.com/signup?utm_source=github&utm_medium=mcp_guide&utm_campaign=laliga_mcp_es&utm_content=free) |
| 1 minuto | 2.880 | [Starter mensual · 20.000 créditos](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=mcp_guide&utm_campaign=laliga_mcp_es&utm_content=starter) |

Son tres resultados dentro del mismo mercado. Si además sigues la Premier con otra petición igual, el consumo a cinco minutos sube a **1.152 créditos**. Suma las peticiones adicionales y los reintentos facturables. [Consulta las tarifas](https://parlay-api.com/pricing) o pide al asistente que llame una vez a `parlayapi_get_pricing` sin argumentos para comprobar los precios en dólares y los créditos de cada plan.

[¿Cuánto cuesta pedir una segunda página de LaLiga?](odds-page-cost.md#laliga) Repite el cálculo con las lecturas que te han cobrado.

[¿Cuántas consultas puedo hacer con mi saldo actual?](remaining-credits.md#españa) Calcula el coste antes de volver a consultar LaLiga.
