"""Issuer and structure facts for each fund (from prospectuses, SAIs, 10-Ks and issuer pages; see Appendix B)."""

DD = {
    "SPUS": dict(trust="Tidal ETF Trust (prospectus and supplement of 16 Nov.\\ 2026)", manager="Tidal Investments LLC (adviser); ShariaPortfolio, Inc. (sub-adviser)",
                 domicile="US (1940 Act fund)"),
    "SPWO": dict(trust="SP Funds Trust (prospectus of 27 Feb.\\ 2026)", manager="ShariaPortfolio, Inc. (adviser); Tidal Investments LLC (sub-adviser)", domicile="US (1940 Act fund)"),
    "SPTE": dict(trust="SP Funds Trust (prospectus of 27 Feb.\\ 2026)", manager="ShariaPortfolio, Inc. (adviser); Tidal Investments LLC (sub-adviser)", domicile="US (1940 Act fund)"),
    "SPRE": dict(trust="Tidal ETF Trust (prospectus and supplement of 16 Nov.\\ 2026)", manager="Tidal Investments LLC (adviser); ShariaPortfolio, Inc. (sub-adviser)", domicile="US (1940 Act fund)"),
    "SPSK": dict(trust="Tidal ETF Trust (prospectus and supplement of 16 Nov.\\ 2026)", manager="Tidal Investments LLC (adviser); ShariaPortfolio, Inc. (sub-adviser)", domicile="US (1940 Act fund)"),
    "HLAL": dict(trust="Listed Funds Trust (prospectus of 30 Sept.\\ 2026)", manager="Wahed Invest LLC (adviser)", domicile="US (1940 Act fund)"),
    "UMMA": dict(trust="Listed Funds Trust (prospectus of 30 Sept.\\ 2026)", manager="Wahed Invest LLC (adviser)", domicile="US (1940 Act fund)"),
    "MNZL": dict(trust="EA Series Trust", manager="Empowered Funds, LLC (EA Advisers), adviser; Manzil Investment Advisors, LLC, sub-adviser",
                 domicile="US (1940 Act fund)"),
    "AMGR": dict(trust="Amana Mutual Funds Trust", manager="Saturna Capital Corporation (adviser); Vident Advisory, LLC (sub-adviser, trading)", domicile="US (1940 Act fund)"),
    "AMEI": dict(trust="Amana Mutual Funds Trust", manager="Saturna Capital Corporation (adviser); Vident Advisory, LLC (sub-adviser, trading)", domicile="US (1940 Act fund)"),
    "AMEM": dict(trust="Amana Mutual Funds Trust", manager="Saturna Capital Corporation (adviser); Vident Advisory, LLC (sub-adviser, trading)", domicile="US (1940 Act fund)"),
    "WSHR": dict(trust="Ontario mutual fund trust (NI 81-102)", manager="Mackenzie Financial Corporation (trustee, manager, portfolio manager); Wealthsimple (promoter)",
                 domicile="Canada"),
    "GLDM": dict(trust="World Gold Trust (grantor trust, not a 1940 Act fund)", manager="WGC USA Asset Management (sponsor); BNY Mellon (trustee); JPMorgan (custodian)",
                 domicile="US (grantor trust)"),
    "IAU": dict(trust="iShares Gold Trust (New York grantor trust)", manager="iShares Delaware Trust Sponsor (BlackRock); BNY Mellon (trustee); JPMorgan (custodian)",
                domicile="US (grantor trust)"),
    "SGOL": dict(trust="abrdn Gold ETF Trust (grantor trust)", manager="abrdn ETFs Sponsor LLC (sponsor); BNY Mellon (trustee); ICBC Standard Bank (custodian, per 2024 10-K)",
                 domicile="US (grantor trust)"),
}

SPECIFIC = {
    "MNZL": "Its prospectus states that uninvested cash is held in non-interest-bearing accounts and that any interest received is given to charity; its Shariah auditor is IFAAS. In September 2026 its portfolio manager changed (Mustafa Elkalza replaced Khurram Agha).",
    "AMGR": "Saturna states that the ETF makes no investment that pays interest. A fourth Amana ETF, a sukuk fund, was in the March 2026 filing but not in the June 2026 prospectus, and did not launch.",
    "AMEI": "Saturna states that the ETF makes no investment that pays interest. Its first distribution, and so its first purification factor, had not been paid by 10 December 2026.",
    "AMEM": "Saturna states that the ETF makes no investment that pays interest. It is the smallest fund in this study.",
    "HLAL": "Under its trust's declaration, the trustees may liquidate a fund without a shareholder vote, for example if it fails to reach a viable size (standard for US ETFs).",
    "UMMA": "Under its trust's declaration, the trustees may liquidate a fund without a shareholder vote (standard for US ETFs).",
    "WSHR": "Its Shariah audit fatwa (Ratings Intelligence Partners) is published on Wealthsimple's site; the latest is dated 30 June 2026. US shares were 41\\% of the fund in Mackenzie's March 2026 report and 48\\% on Wealthsimple's page; this report assumes 40\\%.",
    "IAU": "Its trustee's arrangement with the custodian leaves no gold in unallocated form in the trust's account at the end of each business day.",
    "SGOL": "It holds only bars refined on or after 1 January 2012.",
    "GLDM": "Creations and redemptions pass through unallocated accounts; the custodian then allocates specific bars to the trust.",
}
