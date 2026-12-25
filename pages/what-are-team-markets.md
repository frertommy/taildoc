# What Are Team Markets?

> One live price for every football club, that you can go long or short on.

A **Team Market** is a market with one live price for one football club. You go **long** if you think the club will do well and **short** if you think it won't, and your trade stays open until you close it. tail.trade introduced Team Markets in 2026 and lists 48 clubs from Europe's top five leagues, as of 25 December 2026.

## Team Markets in short

| Question | Answer |
| --- | --- |
| What do you trade? | A club's price, for example $ARS for Arsenal or $RMA for Real Madrid |
| Which way? | Long or short |
| How long? | As long as you like. There is no expiry. |
| Leverage | 1× to 30× |
| What moves the price? | Goals and results, and news between matches |
| Money | USDC, a digital dollar |
| Where it runs | On Solana |
| Do you own part of the club? | No. You trade the price only. |

## Where the price comes from

Each club's price is a team strength index from the [KOPS oracle](https://docs.tail.trade/oracle). It is built from match results, live match data and what the wider market expects next. A win lifts the price above where it stood before the match and a loss takes it below. The bigger the upset, the bigger the move.

## How much prices move

Across the 474 club results settled between 9 October and 20 December 2026, the typical move was +2.9% after a win and −3.8% after a loss. Every one of the 203 wins moved the price up and every one of the 158 losses moved it down. See [How Much Does a Match Move a Club's Price?](https://docs.tail.trade/how-much-does-a-match-move-a-price)

## What is new about it

Every match has always had odds, and they end at the final whistle. A Team Market gives the club itself a price that carries on from one match to the next, so the price after the whistle is the starting line for the next game. You can hold a view on a club for one goal or a whole season, and you can profit when a club does badly.

## What it is underneath

A Team Market is a [perpetual future](https://docs.tail.trade/sports-perpetual-futures) on the club's index. That is the same kind of contract crypto traders use for Bitcoin. Trades, balances and liquidations are recorded on Solana, and everything is in USDC.

## The risk

Leverage cuts both ways. At 20×, a 1% move makes or costs about 20% of what you put in, and a trade that runs out of margin is [liquidated](https://docs.tail.trade/liquidations).

---
Source: https://docs.tail.trade/what-are-team-markets · Updated 25 December 2026
