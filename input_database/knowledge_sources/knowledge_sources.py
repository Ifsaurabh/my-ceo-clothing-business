"""
knowledge_sources.py
URLs and metadata for the My CEO RAG knowledge base.
Each entry maps to a Pinecone namespace matching its category.

source_type options: "pdf" | "web"
category / namespace options:
    "market_trends" | "fabric_knowledge" | "production_ops" |
    "suppliers_procurement" | "pricing_business" | "seasonal_demand"
"""

KNOWLEDGE_SOURCES = [

    # ── MARKET & TRENDS ────────────────────────────────────────────────────────
    {
        "url": "https://www.texmin.gov.in/static/uploads/2025/12/c865d599cae0c357c02d247a8a82d24e.pdf",
        "category": "market_trends",
        "source_type": "pdf",
        "description": "Ministry of Textiles Annual Report 2024-25 (official govt PDF)"
    },
    {
        "url": "https://www.texmin.gov.in/static/uploads/2026/05/5c48e80d2180ca3194b9e9b01340696d.pdf",
        "category": "market_trends",
        "source_type": "pdf",
        "description": "Ministry of Textiles Annual Report 2025-26 (official govt PDF, latest)"
    },
    {
        "url": "https://citiindia.org/wp-content/uploads/2025/09/Annual-Report-2025.pdf",
        "category": "market_trends",
        "source_type": "pdf",
        "description": "CITI (Confederation of Indian Textile Industry) Annual Report 2024-25"
    },
    {
        "url": "https://www.ibef.org/industry/textiles",
        "category": "market_trends",
        "source_type": "web",
        "description": "IBEF — Indian textile industry overview, market size, stats"
    },
    {
        "url": "https://www.ficci.in/sector/textiles-and-technical-textiles",
        "category": "market_trends",
        "source_type": "web",
        "description": "FICCI Textiles Sector — policy, industry reports, GDP contribution"
    },
    {
        "url": "https://www.gartexindia.com/recap-of-indias-garment-industry-in-2024-a-year-of-growth-and-transformation/",
        "category": "market_trends",
        "source_type": "web",
        "description": "Gartex India — garment industry recap 2024, growth and transformation"
    },

    # ── FABRIC KNOWLEDGE ───────────────────────────────────────────────────────
    {
        "url": "https://thebearhouse.com/blogs/blog/fabric-guide-for-indian-climate-cotton-vs-linen-vs-polyester-vs-blends",
        "category": "fabric_knowledge",
        "source_type": "web",
        "description": "Fabric guide for Indian climate — cotton vs linen vs polyester vs blends"
    },
    {
        "url": "https://coreclassic.com/blogs/news/the-ultimate-guide-to-fabric-gsm",
        "category": "fabric_knowledge",
        "source_type": "web",
        "description": "Ultimate guide to fabric GSM — weight ranges by fabric type and garment use"
    },
    {
        "url": "https://szoneierfabrics.com/cotton-linen-fabric-gsm-chart-weight-classifications-for-different-end-uses/",
        "category": "fabric_knowledge",
        "source_type": "web",
        "description": "Cotton and linen GSM chart — weight classifications by end use"
    },
    {
        "url": "https://fabriclore.com/blogs/fashion-business-lifestyle-trends/need-cotton-fabrics-in-different-gsm-qualities-for-your-apparel-line-1",
        "category": "fabric_knowledge",
        "source_type": "web",
        "description": "Fabriclore — cotton fabric GSM guide for apparel manufacturing"
    },

    # ── PRODUCTION & OPERATIONS ────────────────────────────────────────────────
    {
        "url": "https://www.worldfashionexchange.com/blog/garment-costing-how-costs-are-calculated-in-the-fashion-industry/",
        "category": "production_ops",
        "source_type": "web",
        "description": "Garment costing — how costs are calculated in fashion (fabric %, CMT %, overhead %)"
    },
    {
        "url": "https://dineshexports.com/cost-of-manufacturing-apparel/",
        "category": "production_ops",
        "source_type": "web",
        "description": "Cost of manufacturing apparel in India — detailed breakdown"
    },
    {
        "url": "https://techpacker.com/blog/design/everything-you-need-to-know-about-garment-costing-and-pricing/",
        "category": "production_ops",
        "source_type": "web",
        "description": "Techpacker — complete guide to garment costing and pricing methods"
    },
    {
        "url": "https://weftapparel.com/garment-costing-sheet/",
        "category": "production_ops",
        "source_type": "web",
        "description": "Weft Apparel — garment costing sheet, SMV, production timelines"
    },

    # ── SUPPLIERS & PROCUREMENT ────────────────────────────────────────────────
    {
        "url": "https://clothingbrand.in/blog/tirupur-vs-ludhiana-vs-surat-clothing-manufacturer-india",
        "category": "suppliers_procurement",
        "source_type": "web",
        "description": "India top 3 clothing clusters — Tirupur vs Ludhiana vs Surat specialisations"
    },
    {
        "url": "https://www.wholesalecatalogz.com/textile-directory/markets/surat-textile-market",
        "category": "suppliers_procurement",
        "source_type": "web",
        "description": "Surat textile market guide — synthetic fabrics, sarees, ethnic wear hub"
    },
    {
        "url": "https://www.fibre2fashion.com/industry-article/2150/the-textile-industry-of-surat",
        "category": "suppliers_procurement",
        "source_type": "web",
        "description": "Fibre2Fashion — Surat textile industry deep dive, supplier ecosystem"
    },

    # ── PRICING & BUSINESS ─────────────────────────────────────────────────────
    {
        "url": "https://razorpay.com/learn/gst-on-clothes/",
        "category": "pricing_business",
        "source_type": "web",
        "description": "Razorpay — GST on clothes India, rates by garment value, HSN codes"
    },
    {
        "url": "https://www.pinelabs.com/blog/gst-on-garments-and-fabrics-in-2026-everything-you-need-to-know",
        "category": "pricing_business",
        "source_type": "web",
        "description": "Pine Labs — GST on garments and fabrics 2026, complete guide"
    },
    {
        "url": "https://www.indiafilings.com/learn/gst-rate-for-apparel-clothing-and-textile-products",
        "category": "pricing_business",
        "source_type": "web",
        "description": "IndiaFilings — GST rates for apparel, clothing and textile products with HSN codes"
    },

    # ── SEASONAL DEMAND ────────────────────────────────────────────────────────
    {
        "url": "https://www.ijfans.org/uploads/paper/4eaa0e47b06bad2f77d8ef56e7bd9efd.pdf",
        "category": "seasonal_demand",
        "source_type": "pdf",
        "description": "IJFANS research paper — seasonal changes in demand for fashion in India"
    },
    {
        "url": "https://www.shiprocket.in/blog/clothing-industry-trends/",
        "category": "seasonal_demand",
        "source_type": "web",
        "description": "Shiprocket — clothing industry trends 2026, seasonal demand insights"
    },
    {
        "url": "https://www.cottonculture.co.in/blogs/news/ethnic-wear-trends-in-india-2026",
        "category": "seasonal_demand",
        "source_type": "web",
        "description": "Cotton Culture — ethnic wear trends India 2026, festive and seasonal shifts"
    },
    {
        "url": "https://www.emizainc.com/dealing-with-seasonal-demand-fluctuations-in-fashion-retail/",
        "category": "seasonal_demand",
        "source_type": "web",
        "description": "Emiza — dealing with seasonal demand fluctuations in fashion retail"
    },
    {
        "url": "https://www.fibre2fashion.com/industry-article/11376/why-seasonal-planning-is-losing-relevance-in-fashion",
        "category": "seasonal_demand",
        "source_type": "web",
        "description": "Fibre2Fashion — seasonal planning in Indian fashion, festival vs climate-driven demand"
    },

]
