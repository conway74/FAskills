# Introducing FAskills 3.0: The AI Credit Analyst

**Subtitle:** Why I taught my AI to think like a pessimist (and why you should too).

---

The stock market is a weighing machine in the long run, but in the short run, it’s a voting machine. And in 2026, the votes are being cast by algorithms, macro-affordability crises, and geopolitical shocks.

While everyone is focused on "Growth" and "AI narratives," I realized my financial analysis toolkit (`FAskills`) was missing a critical perspective: **The Pessimist.**

So, I built a **Chief Risk Officer (CRO)** agent.

## The Problem: Equity Research is Too Optimistic
Most AI financial tools act like equity sales desks. They look for:
- 📈 Revenue growth
- 🚀 TAM expansion
- 🤖 "AI Strategy" buzzwords

They rarely ask the questions that actually kill companies:
- "Can they refinance their 2027 debt wall?"
- "What if tariffs destroy their gross margin?"
- "Is their supply chain resilient to resource nationalism?"

## Enter the `credit-analyst` Skill
I’ve updated `FAskills` with a new module that ignores the hype and focuses purely on **downside protection**.

### 1. Market-Implied Probability of Default (Merton Model)
Instead of relying on lagging ratings agencies, I implemented the **Merton Distance-to-Default** model. It uses the company’s own stock volatility to estimate the probability that its assets will fall below its debt value.
*If the market is jittery, the CRO knows it before the 10-Q is filed.*

### 2. Synthetic "Shadow Ratings"
Using Python to calculate **Interest Coverage** and **Net Debt/EBITDA**, the agent assigns a real-time "Shadow Rating" (e.g., `BBB-`).
*Example:* A tech darling might have a $1T market cap, but if its coverage ratio drops below 2.0x, it gets a "Junk" rating from my AI.

### 3. The "2026 Macro-Prudential" Lens
Drawing from the latest industry research on credit risk, I instructed the CRO persona to specifically hunt for:
- **Macro-Affordability:** Can the customer base actually afford price hikes?
- **Climate Adaptation:** Are physical assets un-insurable?
- **Concentration Risk:** Is 20% of revenue coming from a single shaky region?

## How it Works
It’s open source. You can run it locally with Claude/Gemini.

```bash
/credit-analyst TSLA
```

**Output Snippet:**
> **Internal Rating:** BBB+ (Stable)
> **Thesis:** "Strong liquidity ($20B cash) offsets electric vehicle margin compression. However, supply chain concentration in battery materials remains a key tail risk."

## Why This Matters
In 2026, "Return OF Capital" is just as important as "Return ON Capital." By combining the optimism of the `financial-researcher` (Buffett, Wood, Lynch) with the pessimism of the new `credit-analyst`, you get a complete picture.

[Link to GitHub Repo]
