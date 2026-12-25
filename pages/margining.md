# Margining

> How your money backs your trades.

By default trades are **cross-margin**: all the cash in your account backs all your open trades. A trade can therefore lose more than the amount you typed in. With **isolated** margin only the money set aside for that trade backs it.

## Leverage

Leverage goes up to 30×. To open a trade, 5% of its full size must be free in your account.

| $50 at | Trade size | Needed in your account |
| --- | --- | --- |
| 10× | $500 | $50 |
| 20× | $1,000 | $50 |
| 30× | $1,500 | $75 |

Fees come on top.

## Margin Ratio

margin ratio = equity / total position value

equity = your cash + open profit or loss, with fees and funding counted

| Threshold | Level | What it means |
| --- | --- | --- |
| Initial margin | 5% | Needed to open a trade |
| Maintenance margin | 2.5% | Below this, a trade can be liquidated |

---
Source: https://docs.tail.trade/margining · Updated 25 December 2026
