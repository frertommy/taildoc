# Architecture

> How the tail.trade protocol executes trades.

tail.trade is a perpetual futures exchange on **Solana**. Trades, balances and liquidations are recorded on-chain. Two sources fill your order: a virtual market maker that is always there, and an order book where traders and market makers leave their own prices.

## Virtual AMM

Each market has a **virtual automated market maker** (vAMM) that provides baseline liquidity. The vAMM uses a constant-product curve with concentrated liquidity around the oracle price, so there is a price to trade at even when few other orders are waiting.

The vAMM is "virtual" — there are no real assets in the pool. It functions purely as a pricing and execution mechanism.

### Dynamic Peg

The vAMM center price is continuously re-pegged to the oracle price. This ensures the vAMM always quotes around the current fair value rather than a stale historical price. Re-pegging is automatic, so quotes stay centred on fair value as the index moves.

### Configurable Depth

Each market's vAMM depth is configured independently based on expected volatility and trading demand. Deeper pools absorb larger trades with less price impact. Pool depth can be adjusted by the protocol as markets mature.

## Decentralized Limit Order Book (DLOB)

On top of the vAMM, tail.trade runs a **decentralized limit order book**. Market makers and keepers place resting limit orders that compete with the vAMM to fill incoming taker flow.

When a taker order arrives, the matching engine compares available execution prices across both the DLOB and the vAMM. The taker always receives the best available price — if a resting limit order offers a tighter spread than the vAMM, the limit order fills first.

### Keepers

Programs called **keepers** watch the order book, match orders, trigger take-profits and stop-losses, and carry out liquidations.

### DLOB Health

As markets mature, the share of volume filled by the DLOB relative to the vAMM is expected to grow. This ratio is a key health metric — higher DLOB fill percentage indicates more organic market making activity and tighter spreads for traders.

## Matching Engine

The matching engine determines execution priority across all liquidity sources. For each incoming taker order, the engine evaluates:

1. **DLOB limit orders** — Resting limit orders at or better than the taker's price are matched in price-time priority.
2. **vAMM** — Any remaining unfilled quantity executes against the virtual AMM at the curve-determined price.

This priority stack ensures takers always get the best available price while makers can compete to provide tighter liquidity.

## Settlement

All positions are settled in **USDC**. There are no synthetic tokens, no rebasing, no token conversions. PnL is computed as the difference between entry and exit price multiplied by position size, paid directly in USDC.

---
Source: https://docs.tail.trade/architecture · Updated 25 December 2026
