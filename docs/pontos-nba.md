# Pontos de um jogador da NBA · Sua IA contou uma devolução como derrota?

[English](nba-player-points.md)

Você pegou mais de 40 pontos e o jogador terminou com 40. A planilha marcou prejuízo. Quantas vezes isso aconteceu no seu histórico?

Separei uma linha **fictícia** da [amostra pública da NBA](https://parlay-api.com/v1/sandbox/sports/basketball_nba/props?markets=player_points) de 28 de dezembro de 2026. Os valores podem mudar de uma consulta para outra. Use este recorte para reproduzir o teste.

```json
{
  "player": "Sandbox Tatum",
  "market_key": "player_points",
  "period": "FULL",
  "line": 40.0,
  "over_price": 120,
  "under_price": -140,
  "is_sandbox": true
}
```

## Cole o trecho acima e este pedido no seu assistente

> Faça a conta sem acessar a internet. Considere uma aposta simples de R$ 10 em mais de 40 pontos, com o jogador elegível, placar final confirmado e devolução se ele fizer exatamente 40. Mostre o lucro líquido e o total devolvido ou pago se ele fizer 39, 40 ou 41. A cotação está no formato americano. Se só a linha mudar para 40,5, qual resultado muda? Se faltar over_price, dá para calcular o pagamento com 41 pontos usando só under_price? Não peça chave de API.

**Confira a resposta.** Com 39, você perde os R$ 10. Com 40, recebe os R$ 10 de volta e fica no zero a zero. Com 41, a cotação +120 equivale a 2,20 em decimal. Voltam R$ 22, dos quais R$ 12 são lucro. Se a linha subir para 40,5, só muda o cenário de 40 pontos, que vira derrota. A cotação de menos de 40 pontos não permite deduzir o valor exato da outra ponta.

## Rode o teste no seu computador com Python 3

Colunas da saída em ordem de leitura — linha, pontos, lucro líquido e retorno total.

```python
from decimal import Decimal

def lucro(points, line, over_price):
    if points is None or line is None or over_price is None:
        return None
    if abs(over_price) < 100:
        raise ValueError("Cotação americana inválida")
    if points == line:
        return 0
    if points < line:
        return -10
    if over_price < 0:
        return Decimal(1000) / abs(over_price)
    return Decimal(10) * over_price / 100

for line in (40, 40.5):
    for points in (39, 40, 41):
        net = lucro(points, line, 120)
        print(line, points, net, 10 + net)
assert lucro(41, 40, None) is None
```

Confira as regras da casa sobre prorrogação e participação do jogador. Deixe resultados pendentes em aberto. Ao salvar outra cotação, registre jogo, jogador, casa, mercado, período, lado, linha, horário e o identificador da seleção, se houver. Guarde as linhas de 40 e 40,5 separadamente.

## Consulte os pontos dos jogadores uma vez

[Abra o guia da NBA](https://parlay-api.com/player-props-api?utm_source=github&utm_medium=mcp_guide&utm_campaign=pontos_nba_mcp_br&utm_content=quickstart#quickstart) em outra aba. Guarde sua chave no terminal. O primeiro comando verifica a cobertura sem gastar créditos. Mesmo se houver registros, ainda falta confirmar jogador, lado e cotação. Rode o segundo comando uma vez para buscar uma página (3 créditos mesmo se vier vazia). Confira o consumo nos cabeçalhos e pare. Se o jogador não aparecer nessa página, revise os filtros antes de gastar mais.

Em **30 noites de seis horas**, uma página por hora consome 180 × 3 = **540 créditos**. [O plano gratuito inclui 1.000 créditos por mês](https://parlay-api.com/signup?utm_source=github&utm_medium=mcp_guide&utm_campaign=pontos_nba_mcp_br&utm_content=free). Para atualizar o painel a cada dois minutos, são 5.400 páginas e **16.200 créditos**. [O Starter inclui 20.000 créditos por US$ 5 mensais](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=mcp_guide&utm_campaign=pontos_nba_mcp_br&utm_content=starter). Com duas páginas por atualização, o consumo sobe para 32.400. Inclua também as outras consultas e tentativas cobradas. [Compare os planos](https://parlay-api.com/pricing?utm_source=github&utm_medium=mcp_guide&utm_campaign=pontos_nba_mcp_br&utm_content=plans).

[Onde foram parar meus créditos?](remaining-credits.md#brasil) Confira o gasto com apostas em jogadores da NBA antes de repetir a consulta.
