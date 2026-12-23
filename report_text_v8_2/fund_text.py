# Hand-written text for each fund page. LaTeX-ready (special characters escaped).
# Every factual statement comes from the sources listed in etf_facts.csv or the
# fund's own pages (retrieved Sept--Dec 2026). Numbers from our own analysis are
# NOT written here: the generator fills them in from the result files.

FUNDS = {}

FUNDS["WSHR"] = dict(
    name="Wealthsimple Shariah World Equity Index ETF",
    tag="The only halal ETF listed in Canada: a low-volatility, quality-tilted fund of developed-market stocks, priced in Canadian dollars.",
    issuer="Wealthsimple (Mackenzie)",
    listing="Cboe Canada, CAD",
    launch="12 May 2021",
    strategy="Index: Dow Jones Islamic Market Developed Markets Quality and Low Volatility Index (CAD)",
    rebalance="Quarterly",
    distribution="Quarterly",
    shariah="Fund and index certified by Ratings Intelligence Partners; semi-annual Shariah audit certificate",
    purification="Published every quarter; audit certificate: CAD 0.00357 per unit for Jul--Dec 2025",
    what=(
        "WSHR is the only halal ETF that trades in Canadian dollars on a Canadian exchange, which makes it the "
        "simplest halal fund for a Canadian to hold: no currency conversion and no US withholding tax on the investor's side. "
        "Despite the ``world'' in its name, it holds only \\emph{developed}-market stocks with the best mix of quality and low volatility. The US is the largest country (41\\% in Mackenzie's March 2026 report, 48\\% on Wealthsimple's page), then Japan, Switzerland and the UK."
    ),
    how=(
        "The index starts from the Dow Jones Islamic Market developed-markets universe, already screened for Shariah "
        "compliance. Within each sector it ranks companies on a multi-factor score of quality and low volatility and keeps the "
        "best, then weights them by the \\emph{inverse of their volatility}: the calmest stocks, not the largest companies, get "
        "the largest weights. No holding is much above 1\\%, and its top ten "
        "are only about 10\\% of the fund, the most spread out in this report."
    ),
    shariah_text=(
        "Ratings Intelligence Partners certifies the fund and its index; its Shariah Control Committee publishes a "
        "semi-annual audit certificate (signed by Dr.~Mohamed A.~Elgari). The screen excludes companies earning over 5\\% "
        "of income from alcohol, tobacco, pork, weapons, conventional finance or adult entertainment, and over-leveraged "
        "companies. With no fund-specific board, the board line scores 1 of 2."
    ),
    holdings=[("Republic Services", 1.13), ("Coca-Cola", 1.13), ("Procter \\& Gamble", 1.09), ("Linde", 1.05),
              ("Air Liquide", 1.04), ("Schindler", 1.04), ("Novartis", 0.99), ("Colgate-Palmolive", 0.98),
              ("Essity", 0.97), ("Johnson \\& Johnson", 0.96)],
    holdings_date="17 Nov.\\ 2026",
    best_for="A Canadian who wants a calm, very diversified core equity holding in CAD, inside a TFSA or RRSP, without dealing with US dollars.",
    not_for="Investors who want to keep up with the US market in strong years: the low-volatility tilt lagged world stocks since launch.",
    watch="Thin trading on Cboe Canada (about 20{,}000 units a day): use limit orders, and check prices on the exchange, as Yahoo's quotes are sometimes stale.",
)

FUNDS["MNZL"] = dict(
    name="Manzil Russell Halal USA Broad Market ETF",
    tag="A broad US halal fund that starts from the Russell 1000, adds an ethical screen, and holds almost 500 companies.",
    issuer="Manzil Investment Advisors (sub-adviser); EA Advisers (adviser)",
    listing="Nasdaq, USD",
    launch="18 November 2025",
    strategy="Index: Russell IdealRatings Manzil Halal USA Broad Market Custom Index",
    rebalance="Quarterly",
    distribution="Annual (one so far, Dec.\\ 2025)",
    shariah="Independent three-member Shariah board; IFAAS as external Shariah auditor",
    purification="Quarterly estimate promised; none found online (Dec.\\ 2026)",
    what=(
        "MNZL is the newest broad US halal fund and the only one sponsored by a Canadian Islamic finance company. Its goal is "
        "the same as SPUS and HLAL, but it starts from the Russell 1000 rather than the S\\&P 500, so it holds about 490 "
        "companies, more than twice as many. An ethical screen on top of the Shariah screen removes some of the largest US "
        "technology companies: NVIDIA and Microsoft, top-three holdings of SPUS and HLAL, are not in its top ten, and Apple "
        "alone is about 17\\% of the fund."
    ),
    how=(
        "FTSE Russell builds the index from the Russell IdealRatings 1000 Islamic Index: Russell 1000 companies screened by "
        "IdealRatings with ratings based on AAOIFI standards. Manzil's custom version then excludes further companies on "
        "ethical grounds and weights the rest by market value. Being young and small, the fund trades only "
        "a few thousand shares a day."
    ),
    shariah_text=(
        "MNZL has the strongest governance set-up among the young funds: a named, independent three-member Shariah board "
        "and an external Shariah auditor (IFAAS). Its screen caps debt and cash at 33\\% of average market value, looser than "
        "AAOIFI's 30\\% (score 1). Purification is the gap: the prospectus promises a quarterly per-share estimate on the "
        "fund's website, but none was found there in December 2026, so this report assumes 5\\% of dividends, which barely "
        "affects cost."
    ),
    holdings=[("Apple", 17.13), ("Broadcom", 5.66), ("Tesla", 3.89), ("Eli Lilly", 3.81), ("AMD", 3.17),
              ("Micron", 3.00), ("Johnson \\& Johnson", 2.28), ("AbbVie", 1.74), ("Procter \\& Gamble", 1.30),
              ("Merck", 1.21)],
    holdings_date="12 Nov.\\ 2026",
    best_for="Investors who want the broadest US halal portfolio, an extra ethical screen, and the lowest MER of any halal equity ETF (0.40\\%).",
    not_for="Anyone who needs to trade large amounts quickly, or wants a long track record: the fund is about a year old.",
    watch="Small size (closure risk for any fund under US\\$50 million) and a bid-ask spread that is not published; one stock (Apple) is about 17\\% of the fund.",
)

FUNDS["SPUS"] = dict(
    name="SP Funds S\\&P 500 Sharia Industry Exclusions ETF",
    tag="The largest halal ETF in the world: the Shariah-compliant part of the S\\&P 500.",
    issuer="SP Funds; Tidal Investments (adviser), ShariaPortfolio (sub-adviser)",
    listing="NYSE Arca, USD",
    launch="17 December 2019",
    strategy="Index: S\\&P 500 Shariah Industry Exclusions Index",
    rebalance="Monthly",
    distribution="Monthly",
    shariah="Index Shariah board (Ratings Intelligence, for S\\&P); Raqaba as Sharia adviser and annual auditor",
    purification="Published by SP Funds (calculator; 1.81\\% of dividends, Q1 2026)",
    what=(
        "SPUS holds the companies of the S\\&P 500 that pass a Shariah screen, about 220 of the 500. It is the largest halal "
        "ETF by a wide margin (about US\\$3.4 billion), the most traded, and the cheapest to trade: its median bid-ask spread is "
        "0.02\\%. Because the screen removes banks, insurers and many companies with heavy debt, what remains leans strongly "
        "towards large technology companies: Apple, NVIDIA and Microsoft together are about 35\\% of the fund, and its ten "
        "largest holdings are about 57\\%."
    ),
    how=(
        "S\\&P Dow Jones Indices screens the S\\&P 500 under AAOIFI-based guidelines: it removes companies in prohibited "
        "businesses and keeps only those whose debt is below 30\\% of market capitalization (the limit was tightened to 30\\% "
        "in 2026). The remaining companies are weighted by market capitalization. The fund pays a distribution every month."
    ),
    shariah_text=(
        "SPUS scores well on Shariah quality but not full marks. Its prospectus names a separate Sharia adviser and annual "
        "auditor (Raqaba) and a screen that S\\&P tightened to the AAOIFI 30\\% level in August 2026, and SP Funds publishes "
        "purification factors with a free online calculator. The Shariah board it describes, though, belongs to the index "
        "(Ratings Intelligence's scholars, for S\\&P); no board for the fund itself is named, so it scores 1 on that line. For example, an investor who received \\$100 of SPUS dividends in Q1 2026 would give \\$1.81."
    ),
    holdings=[("Apple", 13.68), ("NVIDIA", 10.63), ("Microsoft", 10.26), ("Alphabet", 4.62), ("Broadcom", 4.59),
              ("Eli Lilly", 3.02), ("Tesla", 2.96), ("AMD", 2.53), ("Micron", 2.39), ("ExxonMobil", 1.85)],
    holdings_date="12 Nov.\\ 2026",
    best_for="Investors who want the most liquid, well-supervised halal fund of large US companies, and accept a heavy technology weight.",
    not_for="Anyone who wants a diversified core: under this report's concentration rule (top ten above 50\\%), SPUS counts as an aggressive fund.",
    watch="Concentration in a handful of technology stocks; it fell 25.8\\% in CAD in 2022. In a TFSA, 15\\% of its (small) dividends is withheld by the US.",
)

FUNDS["HLAL"] = dict(
    name="Wahed FTSE USA Shariah ETF",
    tag="The first broad US halal ETF (2019): the FTSE Shariah USA index of large and mid-sized companies.",
    issuer="Wahed Invest",
    listing="Nasdaq, USD",
    launch="16 July 2019",
    strategy="Index: FTSE Shariah USA Index",
    rebalance="Quarterly",
    distribution="Quarterly",
    shariah="Wahed Shariah Supervisory Board (reports published 2021--2025); Shariyah Review Bureau as adviser; index certified by Yasaar",
    purification="Published every quarter (Wahed: about 5\\% of dividends)",
    what=(
        "HLAL is the oldest of the broad US halal ETFs and, with SPUS, the most widely held. It tracks large and mid-sized US "
        "companies from FTSE's global equity series that pass Yasaar's Shariah screen, about 200 companies. In practice it "
        "behaves almost exactly like SPUS: the two funds' daily returns had a correlation of 0.96 over the last three years, "
        "and both have NVIDIA, Apple and Microsoft as their top three holdings. Its top ten weigh about 60\\%."
    ),
    how=(
        "FTSE Russell builds the index from the large- and mid-cap stocks of the FTSE Global Equity Index Series; Yasaar "
        "screens them and issued the fatwa that certifies the index. FTSE's screen measures debt against \\emph{total assets} "
        "(limit 33.33\\%) rather than against market value. The index is rebalanced quarterly and weighted by market "
        "capitalization. HLAL pays a distribution every quarter."
    ),
    shariah_text=(
        "Wahed has its own Shariah Supervisory Board and publishes its annual reports. Its adviser, the Shariyah Review "
        "Bureau, is not a separate auditor of the fund, so the audit line scores 1 of 2, and the 33.33\\%-of-assets screen "
        "scores 1 against AAOIFI's 30\\%-of-market-value limit. Purification data is published every quarter; this report "
        "uses Wahed's published 5\\% of dividends."
    ),
    holdings=[("NVIDIA", 12.46), ("Apple", 12.28), ("Microsoft", 10.03), ("Alphabet (A)", 5.09), ("Alphabet (C)", 4.10),
              ("Meta Platforms", 4.05), ("Broadcom", 4.01), ("Tesla", 2.65), ("Micron", 2.63), ("Eli Lilly", 2.47)],
    holdings_date="15 Oct.\\ 2026",
    best_for="Investors who already hold it, or prefer Wahed's governance; it is a close substitute for SPUS.",
    not_for="Investors choosing between HLAL and SPUS from scratch: SPUS costs less, trades more and scores higher.",
    watch="The highest top-ten weight of the broad US funds (about 60\\%). The author holds HLAL personally.",
)

FUNDS["SPWO"] = dict(
    name="SP Funds S\\&P World ETF",
    tag="Halal stocks outside the US, split between developed and emerging markets.",
    issuer="SP Funds; ShariaPortfolio (adviser), Tidal Investments (sub-adviser)",
    listing="NYSE Arca, USD",
    launch="19 December 2023",
    strategy="Index: S\\&P Developed ex-US \\& Emerging Markets 50/50 Shariah Index",
    rebalance="Monthly",
    distribution="Monthly",
    shariah="Index Shariah board (Ratings Intelligence, for S\\&P); Raqaba as Sharia adviser and annual auditor",
    purification="Published by SP Funds (calculator; 1.55\\% of dividends, Q1 2026)",
    what=(
        "SPWO is the international complement to SPUS: it holds Shariah-compliant companies outside the US, half in "
        "developed markets and half in emerging markets. About 390 companies are held, but one dominates: Taiwan "
        "Semiconductor (TSMC) is about 20\\% of the fund, followed by Samsung, ASML and Alibaba. That emerging-market and "
        "semiconductor weight is why SPWO was more volatile than world stocks (22.5\\% against 16.1\\% for ACWI over the "
        "last three years)."
    ),
    how=(
        "S\\&P Dow Jones Indices screens developed ex-US and emerging-market stocks for Shariah compliance and builds the "
        "index so that each of the two groups carries half the weight. Within each group, companies are weighted by size. "
        "Because emerging markets are only about a tenth of world market value, the 50/50 rule gives them far more weight "
        "than a world index would."
    ),
    shariah_text=(
        "SPWO has the same Shariah set-up as the other SP Funds: the index's Shariah board (Ratings Intelligence, for S\\&P), "
        "Raqaba as Sharia adviser and annual auditor, and published purification factors. With no board named for the fund "
        "itself, it scores 1 on the board line and full marks on the other three."
    ),
    holdings=[("Taiwan Semiconductor", 20.46), ("Samsung Electronics", 3.53), ("ASML", 2.91), ("Alibaba", 2.91),
              ("SK hynix", 2.58), ("MediaTek", 2.24), ("Roche", 1.59), ("Novartis", 1.37), ("Nestl\\'e", 1.28),
              ("AstraZeneca", 1.27)],
    holdings_date="22 Oct.\\ 2026",
    best_for="Adding non-US halal stocks to a US core, for an investor who accepts emerging-market risk.",
    not_for="A low-risk international holding: one company is a fifth of the fund and emerging markets are half of it.",
    watch="Its published median spread widened to 0.37\\% by December 2026 (0.14\\% in August, the figure used in the costs).",
)

FUNDS["UMMA"] = dict(
    name="Wahed Dow Jones Islamic World ETF",
    tag="About 100 of the largest halal companies outside the US; actively managed.",
    issuer="Wahed Invest",
    listing="Nasdaq, USD",
    launch="7 January 2022",
    strategy="Active; loosely follows the Dow Jones Islamic Market International Titans 100 Index",
    rebalance="Active management",
    distribution="Quarterly",
    shariah="Shariah board from Shariyah Review Bureau, which also audits; index screens by Ratings Intelligence",
    purification="Published by Wahed (5\\% of dividends)",
    what=(
        "UMMA gives exposure to large Shariah-compliant companies outside the US, in both developed and emerging markets. "
        "It is actively managed but stays close to the Dow Jones Islamic Market International Titans 100 Index, the 100 "
        "largest compliant non-US companies, with low turnover. Its largest positions are Asian semiconductor makers: Samsung, SK hynix and TSMC together are about "
        "20\\% of the fund."
    ),
    how=(
        "The starting point is the Titans 100 index from S\\&P Dow Jones Indices, which screens companies for business "
        "activity and financial ratios. The September 2026 prospectus gives the limits as 33\\% each for debt, cash and "
        "interest-bearing securities, and receivables, against 24-month average market value, and 5\\% for prohibited "
        "income. Because it is active, UMMA is not bound to hold the index exactly."
    ),
    shariah_text=(
        "Scholars from the Shariyah Review Bureau sit as the fund's own Shariah board, and the Bureau also carries out the "
        "audit, so the audit line scores 1 of 2. The 33\\% limits score 1 against AAOIFI's 30\\%. Wahed publishes "
        "purification amounts for every distribution, at 5\\% of the dividend, and this report uses them."
    ),
    holdings=[("Samsung Electronics", 8.24), ("SK hynix", 6.61), ("Taiwan Semiconductor", 5.40), ("ASML", 4.25),
              ("Constellation Software", 3.47), ("Roche", 3.19), ("Infineon", 2.96), ("Unilever", 2.63),
              ("Murata Manufacturing", 2.60), ("AstraZeneca", 2.59)],
    holdings_date="16 Sep.\\ 2026",
    best_for="Investors who want international halal stocks with a focus on the largest companies.",
    not_for="Cost-sensitive investors: its 0.65\\% MER is the highest of the passive-style international funds.",
    watch="It fell 28.2\\% in its first year (2022) and took about two years to recover.",
)

FUNDS["SPTE"] = dict(
    name="SP Funds S\\&P Global Technology ETF",
    tag="Halal technology companies from around the world: a concentrated, high-risk sector fund.",
    issuer="SP Funds; ShariaPortfolio (adviser), Tidal Investments (sub-adviser)",
    listing="NYSE Arca, USD",
    launch="30 November 2023",
    strategy="Index: S\\&P Global 1200 Shariah Information Technology Capped Index",
    rebalance="Monthly (capped weights)",
    distribution="Monthly",
    shariah="Index Shariah board (Ratings Intelligence, for S\\&P); Raqaba as Sharia adviser and annual auditor",
    purification="Published by SP Funds (calculator; 2.27\\% of dividends, Q1 2026)",
    what=(
        "SPTE holds Shariah-compliant information-technology companies from the S\\&P Global 1200, about 110 of them. It "
        "is the most volatile fund in this report (29.5\\% a year over three years) and the most concentrated equity fund "
        "after the REIT fund: Apple, TSMC, Microsoft and NVIDIA make up about 43\\%, and the top ten about 64\\%. It gained "
        "the most over the last three years, which says more about the period than about the fund."
    ),
    how=(
        "S\\&P screens the technology sector of its global 1200 index for Shariah compliance and caps the largest weights. "
        "SP Funds' own published figures show the fund trailing its index by 3.35 points a year over three years, six times "
        "its fee; the causes are not published."
    ),
    shariah_text=(
        "Same set-up as the other SP Funds: the index's Shariah board, Raqaba as Sharia adviser and annual auditor, an "
        "AAOIFI-level screen and published purification factors; 1 on the board line, full marks on the other three."
    ),
    holdings=[("Apple", 12.81), ("Taiwan Semiconductor", 10.86), ("Microsoft", 10.04), ("NVIDIA", 8.91),
              ("ASML", 4.80), ("MediaTek", 4.79), ("Broadcom", 4.41), ("SAP", 2.51), ("Micron", 2.22),
              ("Shopify", 2.13)],
    holdings_date="8 Dec.\\ 2026",
    best_for="A small satellite position for a young investor with a long horizon who accepts very large swings.",
    not_for="A core holding: it is a bet on one sector.",
    watch="The 3.35-point annual gap to its own index and a 0.48\\% median spread.",
)

AMANA_SHARIAH = (
    "The Amana funds follow Saturna Capital's Islamic investment policy. Saturna screens more than 5{,}000 stocks every "
    "month against business rules and financial-ratio limits (including the 5\\% prohibited-revenue rule), and Amanie "
    "Advisors certifies the funds every quarter. There is no index-level certificate and no separate fund board, so the "
    "board, audit and screen lines score 1 of 2. Amana publishes purification factors once a year for its funds; the ETFs "
    "had paid no distribution by December 2026, so no figure exists yet."
)

FUNDS["AMGR"] = dict(
    name="Amana Growth ETF",
    tag="An actively managed fund of about 30 large growth companies, from a 40-year-old halal fund family.",
    issuer="Saturna Capital (Amana Funds)",
    listing="Nasdaq, USD",
    launch="24 June 2026",
    strategy="Active; ETF version of the Amana Growth Fund strategy (no index)",
    rebalance="Active management",
    distribution="None paid yet",
    shariah="Saturna Islamic policy; Amanie Advisors certifies quarterly",
    purification="Annual factors for Amana funds; none yet for the ETF",
    what=(
        "AMGR is one of three ETFs that Saturna Capital, manager of the Amana mutual funds since 1986, listed on Nasdaq in "
        "June 2026. It brings the Amana Growth strategy, long-term growth from about 30 large companies, into an ETF. Its "
        "holdings look like a concentrated version of SPUS with more foreign names: Apple, NVIDIA, TSMC, Alphabet, Microsoft "
        "and ASML each weigh 6--8\\%. A fourth fund, an Amana sukuk ETF, was filed in March 2026 but was not among the "
        "three that began trading."
    ),
    how=(
        "There is no index. Saturna's managers pick companies that pass the Islamic screens and show ``financial "
        "sustainability'': strong management, low debt and strong balance sheets. The fund invests at least 80\\% in common "
        "stocks, mostly large companies, and can hold foreign shares."
    ),
    shariah_text=AMANA_SHARIAH,
    holdings=[("Apple", 8.28), ("NVIDIA", 7.14), ("Taiwan Semiconductor", 6.97), ("Alphabet", 6.94),
              ("Microsoft", 6.17), ("ASML", 6.16), ("Broadcom", 5.84), ("Eli Lilly", 4.53), ("AMD", 4.21),
              ("ServiceNow", 3.52)],
    holdings_date="12 Oct.\\ 2026",
    best_for="Investors who trust Amana's long record of active halal management and want it in ETF form.",
    not_for="Most investors today: under US\\$10 million in assets, six months of history and a 0.61\\% fee.",
    watch="Its fate depends on gathering assets; the strategy's long record belongs to the mutual fund, not to this ETF.",
)

FUNDS["AMEI"] = dict(
    name="Amana Equity Income ETF",
    tag="Actively managed halal dividend stocks: the only one of the 15 funds designed for income.",
    issuer="Saturna Capital (Amana Funds)",
    listing="Nasdaq, USD",
    launch="24 June 2026",
    strategy="Active; ETF version of the Amana Income Fund strategy (no index)",
    rebalance="Active management",
    distribution="None paid yet",
    shariah="Saturna Islamic policy; Amanie Advisors certifies quarterly",
    purification="Annual factors for Amana funds; none yet for the ETF",
    what=(
        "AMEI aims for income and growth from about 30 dividend-paying companies. Its holdings mix technology and health "
        "care leaders (TSMC, Eli Lilly, Microsoft) with industrial companies such as Rockwell Automation, W.W.~Grainger and "
        "Illinois Tool Works. It also holds about 6\\% in US dollars; its prospectus lets it place cash in murabaha and wakala "
        "arrangements rather than in interest-bearing deposits. It is the only fund in this report built for income, but it "
        "had not yet paid a distribution, so it cannot yet pass the income test."
    ),
    how=(
        "There is no index. The managers select companies that pass the Islamic screens and have a record of paying "
        "dividends, with an emphasis on quality and low debt."
    ),
    shariah_text=("AMEI follows the same Saturna Islamic policy and Amanie Advisors quarterly certification as AMGR (screens on business activity, debt and interest income; no index certificate, so the board, audit and screen lines score 1 of 2). What differs is the purpose: AMEI is the family's income fund, so purification matters more here than for any other Amana ETF. Dividends are its product, and every dividend carries the small impure share that purification removes. The fund had paid no distribution by 10 December 2026, so neither a yield nor a purification factor exists yet; investors should look for Amana's first annual factor before relying on the fund for halal income."),
    holdings=[("Taiwan Semiconductor", 11.19), ("Eli Lilly", 10.41), ("Microsoft", 6.90), ("US dollars (cash)", 5.68),
              ("Rockwell Automation", 5.34), ("Broadcom", 4.40), ("W.W. Grainger", 4.35), ("Cisco", 3.72),
              ("Johnson Controls", 3.41), ("Illinois Tool Works", 3.20)],
    holdings_date="29 Sep.\\ 2026",
    best_for="Investors who want a halal income fund and are willing to wait for the ETF to establish its distributions.",
    not_for="Investors who need income now, or who want low cost (0.76\\%).",
    watch="Its first distributions: they will decide whether it becomes the first halal ETF to qualify for the income goal.",
)

FUNDS["AMEM"] = dict(
    name="Amana Developing World ETF",
    tag="Actively managed halal stocks in emerging and developing markets.",
    issuer="Saturna Capital (Amana Funds)",
    listing="Nasdaq, USD",
    launch="24 June 2026",
    strategy="Active; ETF version of the Amana Developing World Fund strategy (no index)",
    rebalance="Active management",
    distribution="None paid yet",
    shariah="Saturna Islamic policy; Amanie Advisors certifies quarterly",
    purification="Annual factors for Amana funds; none yet for the ETF",
    what=(
        "AMEM invests in about 30 companies in developing economies or doing much of their business there. Its holdings "
        "range from Asian technology (Samsung, Advantech, TSMC, Delta Electronics) to mining (Barrick, Antofagasta) and "
        "Brazilian industrials (WEG), with about 7\\% in US dollars. It is the most expensive fund in this report (0.91\\%)."
    ),
    how=(
        "There is no index. The managers select emerging-market companies that pass the Islamic screens, with an emphasis "
        "on financial strength."
    ),
    shariah_text=("AMEM uses the same Saturna Islamic policy and Amanie Advisors certification as AMGR, applied to developing markets, where screening is harder: financial statements are less standardised, many large companies are state-linked banks that are excluded at once, and interest income is often reported less clearly. The screen therefore removes a larger share of the market than in the US, which is one reason the fund holds only about 30 names, led by Taiwan and South Korea. As with the other Amana ETFs, no distribution and no purification factor existed by December 2026."),
    holdings=[("Samsung Electronics", 7.54), ("Advantech", 6.92), ("US dollars (cash)", 6.88),
              ("Taiwan Semiconductor", 5.34), ("Barrick Mining", 4.46), ("ASML", 4.24), ("Delta Electronics", 4.12),
              ("Jabil", 4.08), ("Antofagasta", 4.00), ("WEG", 3.83)],
    holdings_date="21 Oct.\\ 2026",
    best_for="Investors who specifically want active emerging-market halal exposure.",
    not_for="Cost-sensitive investors; SPWO gives emerging-market exposure at 0.55\\%.",
    watch="An erroneous price print (\\$53.00 on 6 Aug.\\ 2026, against about \\$24.60) shows how thin its trading is; use limit orders.",
)

FUNDS["SPRE"] = dict(
    name="SP Funds S\\&P Global REIT Sharia ETF",
    tag="Halal real estate investment trusts worldwide: high income, but equity-like risk.",
    issuer="SP Funds; Tidal Investments (adviser), ShariaPortfolio (sub-adviser)",
    listing="NYSE Arca, USD",
    launch="29 December 2020",
    strategy="Index: S\\&P Global All Equity REIT Shariah Capped Index",
    rebalance="Monthly (capped weights)",
    distribution="Monthly",
    shariah="Index Shariah board (Ratings Intelligence, for S\\&P); Raqaba as Sharia adviser and annual auditor",
    purification="Published by SP Funds (calculator; 0.52\\% of dividends, Q1 2026)",
    what=(
        "SPRE holds real estate investment trusts that pass a Shariah screen. Most REITs fail because they borrow heavily, so "
        "only about 22 qualify, and the four largest (Welltower, Goodman Group, Equinix and Sun Communities) are about half "
        "the fund. It pays a high yield, 4.3\\% over the last twelve months, the highest of any halal equity ETF. But its price "
        "behaves like a stock fund's: it fell 33\\% from its 2021 peak to its low in October 2023 and took until June 2026 to "
        "recover."
    ),
    how=(
        "S\\&P screens its global all-equity REIT index for business activity (for example, no REITs earning rent mainly "
        "from prohibited tenants) and for debt, then caps the weight of the largest holdings."
    ),
    shariah_text=(
        "The same Shariah set-up as the other SP Funds (1 on the board line, full marks on the other three). Its purification rate is low (0.52\\% of dividends) because "
        "rental income from compliant REITs contains little prohibited income."
    ),
    holdings=[("Welltower", 13.91), ("Goodman Group", 13.13), ("Equinix", 12.23), ("Sun Communities", 10.89),
              ("Charter Hall", 5.64), ("Janus Living", 5.31), ("Weyerhaeuser", 5.27), ("Equity LifeStyle", 5.09),
              ("Terreno Realty", 4.93), ("EastGroup", 4.82)],
    holdings_date="5 Nov.\\ 2026",
    best_for="Investors who want halal real estate exposure, preferably held in an RRSP, where US withholding tax does not apply.",
    not_for="Holding in a TFSA through a standard account: withholding tax and conversion make it the most expensive equity fund to hold (1.72\\% a year).",
    watch="22 holdings, top ten about 81\\%; it trailed its index by 1.4--2.1 points a year.",
)

FUNDS["SPSK"] = dict(
    name="SP Funds Dow Jones Global Sukuk ETF",
    tag="The only sukuk ETF available to Canadians: the halal alternative to a bond fund.",
    issuer="SP Funds; Tidal Investments (adviser), ShariaPortfolio (sub-adviser)",
    listing="NYSE Arca, USD",
    launch="27 December 2019",
    strategy="Index: Dow Jones Sukuk Total Return (ex-Reinvestment) Index",
    rebalance="Monthly",
    distribution="Monthly",
    shariah="Index Shariah board (Ratings Intelligence, for S\\&P); Raqaba as Sharia adviser and annual auditor",
    purification="Not required (profit from asset-based sukuk)",
    what=(
        "Sukuk are Islamic investment certificates: instead of lending money for interest, the holder owns a share of an "
        "asset or a business venture and receives a share of its rent or profit. SPSK holds about 175 US-dollar, "
        "investment-grade sukuk, most of them issued for the Saudi government (KSA Sukuk Ltd), Gulf banks and companies. "
        "It is the closest a halal investor can get to a bond fund, and it pays a monthly distribution; the yield was "
        "5.1\\% over the last twelve months."
    ),
    how=(
        "The index holds US-dollar sukuk rated investment grade that have been screened for Shariah compliance, weighted by "
        "market value. Sukuk prices still move with interest rates: in the 2022 rate shock the fund fell 10.2\\% in US dollars "
        "(January to October 2022). For a Canadian the worst fall was larger, 14.8\\% from May 2020 to June 2022, because the "
        "Canadian dollar also rose over those years; it was recovered only in November 2024."
    ),
    shariah_text=(
        "Sukuk income is rent and profit from assets rather than interest, and SP Funds does not apply a purification factor to it; this relies on the index provider's Shariah screening of each sukuk structure, since some structures can carry small receivables or incidental impure income. As for the other SP Funds, no board is named for the fund itself, so it scores 1 on the board line and full marks on the other three. "
        "One tax point is uncertain: a US fund's distributions to a Canadian are normally taxed at 15\\% in a TFSA, and the US "
        "exemption for interest-type income may not apply to foreign sukuk; this report assumes the 15\\% applies."
    ),
    holdings=[("KSA Ijarah Sukuk 4.88\\%", 1.68), ("KSA Sukuk 4.27\\%", 1.63), ("KSA Sukuk 4.51\\%", 1.58),
              ("Global Sukuk Ventures 4.25\\%", 1.54), ("SA Global Sukuk 2.69\\%", 1.45), ("SUCI Second Inv.\\ 6\\%", 1.41),
              ("KSA Sukuk 5.27\\%", 1.40), ("KSA Sukuk 2.97\\%", 1.29), ("KSA Sukuk 5.25\\%", 1.22),
              ("KSA Ijarah Sukuk 4.25\\%", 1.20)],
    holdings_date="17 Sep.\\ 2026",
    best_for="Reducing the risk of a halal portfolio over five years or more, ideally held in an RRSP.",
    not_for="Money needed within three years: it lost more than this report allows for a preservation goal, and the 1.5\\% conversion fee each way eats much of its yield over a short period.",
    watch="Heavy exposure to one issuer (Saudi Arabia); it trailed its index by 0.8--1.4 points a year.",
)

GOLD_SHARIAH = (
    "Gold is one of the six ribawi items, so trading it is subject to strict conditions. AAOIFI's standard on gold requires "
    "that the gold be real and specifically identified (allocated, numbered bars) and that it change hands on the spot, "
    "without delayed delivery. US physical gold trusts hold allocated London Good Delivery bars, publish bar lists, and, "
    "according to the World Gold Council, do not lend their gold. Halal screening services such as Musaffa classify "
    "them as halal under AAOIFI's standard, but \\emph{no North American gold ETF holds a formal Shariah certificate}. "
    "The certified alternative, the iShares Physical Gold ETC in London, is not easily available to Canadian retail "
    "investors. This report labels gold trusts ``screened, not certified''. "
)

FUNDS["GLDM"] = dict(
    name="SPDR Gold MiniShares Trust",
    tag="Physical gold bars in a vault, at the lowest fee of any gold ETF.",
    issuer="World Gold Council (sponsor); State Street (marketing agent)",
    listing="NYSE Arca, USD",
    launch="June 2018",
    strategy="Holds allocated physical gold; tracks the LBMA Gold Price PM, less expenses",
    rebalance="n/a",
    distribution="None (gold earns no income)",
    shariah="No Shariah certificate; passes AAOIFI Standard 57 structure per screeners",
    purification="Not required (no income)",
    what=(
        "GLDM owns gold bars and nothing else. Each share is a fractional ownership interest in the bars held for the trust "
        "by its custodian, JPMorgan, in allocated accounts in its London, New York or Zurich vaults. At 0.10\\% a year it is "
        "the cheapest gold ETF."
    ),
    how=(
        "There is no index and no trading strategy: authorized participants deliver gold to create shares and take gold "
        "back when shares are redeemed, so the share price follows the gold price minus the fee."
    ),
    shariah_text=GOLD_SHARIAH + "Its filings describe how shares are created: authorized participants deliver gold into unallocated accounts, and the custodian then allocates specific bars to the trust. For scholars who require \\emph{qabd} of identified gold, what matters is that the trust's own holding is allocated bars, which is the case for all three trusts.",
    holdings=None,
    best_for="The gold part of any halal portfolio: identical to IAU and SGOL in what it holds, and the cheapest.",
    not_for="Investors who require a formal Shariah certificate for every holding.",
    watch="Gold is as volatile as stocks (22.8\\% a year over three years) and fell 30.9\\% from January to November 2026.",
)

FUNDS["IAU"] = dict(
    name="iShares Gold Trust",
    tag="The longest-running low-cost gold trust (2005).",
    issuer="BlackRock (iShares)",
    listing="NYSE Arca, USD",
    launch="28 January 2005",
    strategy="Holds physical gold; tracks the price of gold, less expenses",
    rebalance="n/a",
    distribution="None (gold earns no income)",
    shariah="No Shariah certificate; passes AAOIFI Standard 57 structure per screeners",
    purification="Not required (no income)",
    what=(
        "IAU holds physical gold bars and has the longest history of the three gold trusts in this report, more than 21 "
        "years. Its daily returns are identical to GLDM's and SGOL's (correlation 1.00); the only real difference is the "
        "fee, 0.25\\% a year against 0.10\\% for GLDM. Its long history shows how deep gold's falls can be: it lost 33.5\\% "
        "from August 2011 to June 2013 and took six years to recover."
    ),
    how="Same structure as GLDM: shares are created and redeemed against physical gold, so the price follows gold minus the fee.",
    shariah_text=("IAU has the same structure as GLDM and the same Shariah status: allocated London Good Delivery bars, no Shariah certificate, screened as halal by services such as Musaffa (``screened, not certified''). Its filings add one detail that matters for \\emph{qabd} (possession): gold arrives from authorized participants through unallocated accounts, but the trustee's arrangement with the custodian (JPMorgan) is that no gold may remain in unallocated form in the trust's account at the end of each business day, so what investors own is always specific bars, held in New York, Toronto and London. Scholars who accept allocated gold trusts accept IAU on the same terms as GLDM."),
    holdings=None,
    best_for="Investors who already hold it; switching to GLDM saves 0.15 points a year.",
    not_for="New buyers who can choose GLDM.",
    watch="Higher fee than GLDM and SGOL for the same gold.",
)

FUNDS["SGOL"] = dict(
    name="abrdn Physical Gold Shares ETF",
    tag="Allocated gold bars in London, with a daily published bar list.",
    issuer="abrdn",
    listing="NYSE Arca, USD",
    launch="9 September 2009",
    strategy="Holds allocated physical gold; tracks the price of gold, less expenses",
    rebalance="n/a",
    distribution="None (gold earns no income)",
    shariah="No Shariah certificate; passes AAOIFI Standard 57 structure per screeners",
    purification="Not required (no income)",
    what=(
        "SGOL keeps allocated London Good Delivery bars with ICBC Standard Bank in London, publishes the list of bars every "
        "day, and has the vault inspected by an independent inspector twice a year. Its returns are identical to GLDM's "
        "and IAU's; its fee (0.17\\%) sits between them."
    ),
    how="Same structure as GLDM: shares are created and redeemed against physical gold, so the price follows gold minus the fee.",
    shariah_text=("SGOL has the same Shariah status as GLDM and IAU: allocated bars, no certificate, ``screened, not certified''. Two features are its own. It holds only London Good Delivery bars refined on or after 1 January 2012 (its sponsor's ``responsibly sourced'' policy), and its gold is vaulted in London and Zurich; its custodian was JPMorgan until 2024 and is ICBC Standard Bank according to its 2024 annual report. Creations and redemptions pass through unallocated accounts before bars are allocated, the same mechanism as the other trusts."),
    holdings=None,
    best_for="Investors who value SGOL's daily bar list and single London vault, and accept a fee 0.07 points above GLDM's.",
    not_for="Investors who simply want the cheapest gold exposure (GLDM).",
    watch="Same gold risk as GLDM and IAU.",
)

ORDER = ["SPUS", "HLAL", "MNZL", "WSHR", "SPWO", "UMMA", "SPTE", "SPRE", "SPSK", "AMGR", "AMEI", "AMEM",
         "GLDM", "IAU", "SGOL"]
