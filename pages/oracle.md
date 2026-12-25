# Price Oracle

> How team strength indices are computed.

tail.trade uses the **KOPS oracle** to generate a strength index for every team. There is no existing market for "team strength" — the oracle creates the price by combining everything that matters: results, form, and what the market thinks will happen next.

## What Goes Into the Index

The index reflects three things:

- **Results** — Every match outcome is factored in. A team's full history of wins, losses, and draws shapes its baseline strength.
- **Market expectations** — Between matches, the index also reflects what the broader market expects to happen next. If a star player gets injured or a big transfer is announced, the index adjusts.
- **Live match data** — During a live match, the index updates in real time as the game unfolds.

## When Does the Price Update?

The index is **always live**. Between matches it tracks what the market expects next. During a live match it updates in real time as the game unfolds. When a match ends, the final result is locked in.

## The Core Rule

- A win lifts the price above where it stood before the match.
- A loss takes it below.
- A draw can go either way: good for the underdog, bad for the favourite.

How far it moves depends on how big the surprise was. See [Settlement](https://docs.tail.trade/settlement).

![Aston Villa's price over a month with each match shaded and its score](https://docs.tail.trade/img/price-chart.webp)

*One month of $AVL. The shaded parts are matches, with the score at the bottom.*

For full oracle documentation, see [KOPS Oracle Docs ↗](https://kops.ai)

---
Source: https://docs.tail.trade/oracle · Updated 25 December 2026
