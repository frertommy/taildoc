# How 30× Leverage Works on a Football Club

> Leverage makes the trade bigger than your money. Here is what that did in two real matches.

Leverage multiplies the size of your trade. At 30×, $50 controls a $1,500 trade, so a 1% move in the club's price makes or costs about $15. To open it you need 5% of the full size, $75, free in your account. A move of about 2.5% against you is enough to [liquidate](https://docs.tail.trade/liquidations) it if nothing else is in the account.

## The sums

| $50 at | Trade size | A 1% move is | Liquidated after about |
| --- | --- | --- | --- |
| 5× | $250 | $2.50 | 17.5% |
| 10× | $500 | $5 | 7.5% |
| 20× | $1,000 | $10 | 2.5% |
| 30× | $1,500 | $15 | 2.5% |

These are rough figures with nothing else in the account, before fees and funding. Fees are charged on the full trade size: see [Fees](https://docs.tail.trade/fees).

## When it went right: Gladbach at Stuttgart

On 23 October 2026 Gladbach won 3–2 away at Stuttgart, a result few expected. Their price, $BMG, went from $32.87 to $35.18, up 7.02%.

- **Long at 10×:** a $500 trade made about $35 before fees.
- **Long at 30×:** a $1,500 trade made about $105 before fees.
- **Short at 30×:** liquidated on the way up.

## When it went wrong: Real Madrid at home to Alavés

On 28 November 2026 Real Madrid lost 1–2 at home to Alavés. $RMA fell from $270.54 to $250.12, down 7.55%. It was the biggest single-match move of the season so far.

- **Long at 5×:** down about 38% of what was put in, and still open.
- **Long at 10×:** past the roughly 7.5% a 10× trade can take, so liquidated.
- **Long at 20× or 30×:** liquidated well before full time.

By 25 December $RMA was back at $268.63. The 5× trade was still there to see it. The 30× trade was not.

## How to think about it

Typical match moves are around 3% to 4%, which is more than a 20× or 30× trade can take on the wrong side. High leverage suits a short hold with a stop-loss, or a trade backed by extra cash in the account. For holding through a match, lower leverage gives the trade room. See [Margining](https://docs.tail.trade/margining).

---
Source: https://docs.tail.trade/how-30x-leverage-works · Updated 25 December 2026
