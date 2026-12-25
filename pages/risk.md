# Risk Engine

> How the protocol manages risk and protects solvency.

The risk engine checks margin on every trade, closes trades that run out of it, and refuses prices that look wrong.

## Margin System

All positions are collateralized with USDC. The protocol supports cross-margin (default) where your entire account balance backs all positions, and isolated margin for traders who want to cap risk per position.

| Threshold | Description |
| --- | --- |
| Initial Margin | 5% of the trade's size, needed to open it. |
| Maintenance Margin | 2.5% of the trade's size. Below this it can be liquidated. |

## Liquidation Engine

When a margin ratio falls below 2.5%, the trade can be liquidated. The system closes as much of it as needed, not more. See [Liquidations](https://docs.tail.trade/liquidations).

## Daily Withdrawal Limit

A daily limit on withdrawals for everyone together protects the money on the exchange. See [Funding Your Account](https://docs.tail.trade/funding).

## Oracle Guard Rails

- **Old prices**: if a price hasn't been updated in time, the market doesn't trade on it.
- **Step limit**: one update can move a price only so far, so a single bad number can't blow up a market.

## Open Interest Caps

Each market has a maximum open interest limit. When reached, new positions cannot be opened — only existing positions can be reduced or closed. This prevents the protocol from taking on more risk than it can support.

---
Source: https://docs.tail.trade/risk · Updated 25 December 2026
