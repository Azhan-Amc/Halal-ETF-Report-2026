# Extra hand-written text for the research deck: why each fund ranks where it
# does, and what it can be used for. Facts only from the study's own results.

WHY = {
    "SPUS": "The biggest and most traded halal equity ETF (only the three gold trusts are larger), so it ranks 4th on size and volume. Its 3-year growth (19.3% a year) came mostly from heavy technology weights during a strong tech market; its volatility sits in the middle because it is a US large-company fund.",
    "HLAL": "Second-largest halal equity fund and one of the oldest (2019). It behaves almost exactly like SPUS (0.96 correlation), but grew less over three years (15.8% vs 19.3% a year), a difference that is within the range of luck.",
    "MNZL": "Small and young: under US$50 million and about one year of history, so it ranks near the bottom on size, volume and age, and cannot yet be ranked on growth or Sharpe. Its estimated volatility (19%) is close to SPUS's.",
    "WSHR": "Ranks 1st on Sharpe and 2nd on calmness because its index picks low-volatility, quality stocks: it swung half as much as SPUS. The same tilt is why it grew less (12% a year). It is mid-sized but thinly traded on Cboe Canada.",
    "SPWO": "Mid-sized and young (3 years). Its growth was solid (16.1% a year), but it is one of the most volatile funds because a fifth of it is TSMC and half is in emerging markets.",
    "UMMA": "Mid-sized, about five years old. Its volatility (22%) is above world stocks' because of heavy positions in Asian chip makers; growth of 17.5% a year over three years.",
    "SPTE": "Ranks 1st on growth (26.7% a year) and last on calmness (29.5% volatility): a technology sector fund that gained the most in a tech boom and swings the most. Its Sharpe (0.91) is good but not exceptional once that risk counts.",
    "SPRE": "Ranks near the bottom on growth and Sharpe (4.0% a year; Sharpe 0.25) as property stocks lagged over this period; its volatility (16%) is lower than the equity funds' but far above a bond-like fund's.",
    "SPSK": "The calmest fund (7.6% volatility) and among the most traded of the halal funds, but low growth (4.7% a year): sukuk are the bond-like part of a halal portfolio, so they are built to be steady, not to grow fast.",
    "AMGR": "Bottom of the size and volume tables: under US$10 million and six months old, too young to rank on growth or Sharpe.",
    "AMEI": "Its estimated volatility (13%) would place it among the calmer funds, but estimates from six months of data are not ranked; it is tiny and has paid no distribution yet.",
    "AMEM": "Smallest and least traded fund in the study, six months old; its estimated volatility (19%) understates how jumpy its thinly traded price is.",
    "GLDM": "Large and heavily traded (US$31 billion). Gold rallied over 2024--2026, giving it the 2nd-highest growth (25% a year) and a high Sharpe, but it swings as much as stocks and fell 31% in 2026.",
    "IAU": "The largest and most traded fund in the study (about US$64 billion) and the oldest (2005). Same gold as GLDM; ranks a little lower on growth and Sharpe only because its fee is higher.",
    "SGOL": "Large (about US$7 billion) and the second-oldest fund (2009). Same gold, same results as GLDM within a few hundredths, with a slightly higher fee.",
}

USE_FOR = {
    "SPUS": ["Main US equity holding for a long-term investor who accepts tech concentration", "Most liquid halal ETF: best for large or frequent trades"],
    "HLAL": ["A substitute for SPUS from a different Shariah board (Wahed)", "Keeping an existing position: switching costs may exceed the small gap"],
    "MNZL": ["The broadest US halal portfolio with an added ethical screen", "Lowest MER (0.40%) for a buy-and-hold investor using limit orders"],
    "WSHR": ["Calm core equity holding in CAD, inside any Canadian account", "Avoiding currency conversion and US withholding altogether"],
    "SPWO": ["Adding non-US and emerging-market stocks to a US core", "A satellite position, not a low-risk international holding"],
    "UMMA": ["International large companies with an ESG screen", "Diversifying a US-heavy halal portfolio"],
    "SPTE": ["A small high-growth satellite (5-10%) for a young, long-horizon investor", "Expressing a view on technology inside halal rules"],
    "SPRE": ["Halal real estate and income, held in an RRSP", "Diversifying away from technology (0.44 correlation with SPUS)"],
    "SPSK": ["The steadier, income-paying part of a halal portfolio (5+ years)", "Replacing bonds, ideally in an RRSP with cheap conversion"],
    "AMGR": ["Investors who want Amana's active approach in ETF form", "Watching until it grows past US$100 million"],
    "AMEI": ["A future halal income holding, once distributions start", "Watching: it could become the first G2 Income fund"],
    "AMEM": ["Active emerging-market exposure, for small amounts", "Limit orders only: very thin trading"],
    "GLDM": ["The diversifier in any halal portfolio (10-20%)", "Cheapest way to hold allocated gold bars in an ETF"],
    "IAU": ["Long-standing gold holders; new buyers can pay less with GLDM", "Very large trades (deepest liquidity)"],
    "SGOL": ["Gold holders who value a single London vault and daily bar list", "An alternative to GLDM at 0.07 points more"],
}

RANK_NOTES = {
    "size": ("Why the leaders lead", [
        "The three gold trusts are general-market products: most of their buyers are not Muslim investors.",
        "SPUS is the largest fund built for halal investors, almost four times HLAL.",
        "The new Amana ETFs and MNZL are under US$50 million: a real closure risk."],
        "Size matters for survival and trading cost, not for returns."),
    "volume": ("Why it matters", [
        "More dollars traded each day usually means a tighter bid-ask spread.",
        "Outside gold, only SPUS trades over US$5 million a day.",
        "Under US$1 million a day (WSHR, MNZL, Amana): always use limit orders."],
        "A fund you can't sell cheaply costs more than its MER says."),
    "calmness": ("Why the calm funds are calm", [
        "SPSK holds sukuk, which behave like bonds.",
        "WSHR's index chooses low-volatility, quality stocks by design.",
        "SPTE holds one sector, technology; gold swings as much as stocks."],
        "Match the volatility to the goal: calm for short goals, higher only for long ones."),
    "cagr_3y": ("Why the leaders lead", [
        "2024-2026 was a technology and gold boom: SPTE and the gold trusts led.",
        "Property (SPRE) and sukuk (SPSK) grew least over the same years.",
        "Three years is one market cycle: the order will change."],
        "Past growth describes the period, not the fund's future."),
    "sharpe_3y": ("Why this ranking is weak evidence", [
        "Sharpe = growth per unit of volatility (risk-free rate 0%).",
        "Over three years its uncertainty is about +/- 1.4 (95% range).",
        "With ranges this wide, the order of the funds is mostly noise (a formal comparison of two funds would also use their correlation)."],
        "Use Sharpe to describe, never to pick: this is why the study ranks on quality."),
    "age": ("Why age matters", [
        "A long history shows how a fund behaved in real crashes.",
        "Funds under three years have not lived through a full cycle.",
        "Four funds launched in the last 13 months."],
        "Young funds can be good, but they carry more unknowns."),
}
