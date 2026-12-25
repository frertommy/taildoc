# What Happens to My Trade When My Club Loses?

> The price drops and your trade stays open, unless the drop is more than your margin can take.

When your club loses, its price falls and a long trade shows a loss, but **the trade stays open**. Nothing is settled at the final whistle. The trade ends only when you close it, when your stop-loss closes it, or when it is [liquidated](https://docs.tail.trade/liquidations) because the fall was more than your margin could take.

## A real example: Arsenal in December 2026

| Date | Match | $ARS after | Move |
| --- | --- | --- | --- |
| 9 Dec | Arsenal 2–4 Real Madrid | $346.88 | −4.68% |
| 13 Dec | Arsenal 4–1 Bournemouth | $355.25 | +2.41% |
| 20 Dec | Arsenal 3–2 Man United | $362.36 | +2.00% |

Arsenal's price was $363.91 before the Real Madrid match. Eleven days and two wins later it was $362.36, within half a percent of where it started.

## What that meant at different leverage

For a long opened before the Real Madrid match, with nothing else in the account and before fees and funding:

| Leverage | After the defeat | On 20 December |
| --- | --- | --- |
| 1× | Down 4.7%, still open | Down 0.4% |
| 5× | Down 23%, still open | Down 2% |
| 10× | Down 47%, still open | Down 4% |
| 20× or more | Liquidated: the fall was more than 2.5% | Closed |

The defeat was the same for everyone. Leverage decided who was still in the trade for the two wins that followed.

## How big is a normal loss?

Between 9 October and 20 December 2026, the typical fall after a defeat was 3.8%. The smallest was 0.5% and the largest was 7.5%. A defeat that everyone expected moves the price a little. An upset moves it a lot.

## Giving a trade room

- **Use less leverage around matches.** One match can move a price by 4% or more.
- **Keep extra cash in the account.** With cross-margin it backs your trades.
- **Set a stop-loss.** It closes the trade for you, though a goal can jump the price past it.

See [Margining](https://docs.tail.trade/margining) and [Liquidations](https://docs.tail.trade/liquidations).

---
Source: https://docs.tail.trade/what-happens-when-my-club-loses · Updated 25 December 2026
