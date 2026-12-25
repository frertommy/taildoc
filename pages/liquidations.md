# Liquidations

> What happens when a trade runs out of margin.

If your margin ratio falls below **2.5%**, your trade can be liquidated: the system closes some or all of it so that the loss can't grow.

## How Far Can the Price Move?

Roughly, if nothing else is in your account, before fees and funding:

5×**17.5%**

10×**7.5%**

15×**4.2%**

20×**2.5%**

One match can move a price by 4% or more. At high leverage a single goal can be enough. Extra cash in your account gives a cross-margin trade more room.

## What Happens

1. Your margin ratio drops below 2.5%.
2. The system closes as much of the trade as it needs to.
3. A liquidation fee is charged on the part that was closed.
4. What is left stays in your account.

⚠️**Before a match**, check your leverage. Less leverage or a stop-loss lowers the risk, but a stop-loss can't promise an exact price.

---
Source: https://docs.tail.trade/liquidations · Updated 25 December 2026
