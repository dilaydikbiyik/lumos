"""
Türkiye — the reference Market Pack (fully wired: live TCMB data,
listing bridge, localized fear check-in).
"""
from backend.markets.base import ListingSite, MarketPack

TR = MarketPack(
    code="TR",
    name="Türkiye",
    currency="TRY",
    currency_symbol="₺",
    locale="tr-TR",
    languages=["tr", "en"],

    inflation_source="tcmb_evds",      # live CPI (backend/services/evds_service.py)
    housing_index_source="tcmb_evds",  # housing price index for 19 NUTS2 regions
    regional_housing_source="tcmb_evds",  # 81 provinces, TL/m² unit prices
    population_source="eurostat",
    # NUTS-2 regions, with Eurostat's own labels so the names on screen
    # match the source a reader can go and check.
    population_regions={
        "TR10": "İstanbul",
        "TR21": "Tekirdağ, Edirne, Kırklareli",
        "TR22": "Balıkesir, Çanakkale",
        "TR31": "İzmir",
        "TR32": "Aydın, Denizli, Muğla",
        "TR33": "Manisa, Afyonkarahisar, Kütahya, Uşak",
        "TR41": "Bursa, Eskişehir, Bilecik",
        "TR42": "Kocaeli, Sakarya, Düzce, Bolu, Yalova",
        "TR51": "Ankara",
        "TR52": "Konya, Karaman",
        "TR61": "Antalya, Isparta, Burdur",
        "TR62": "Adana, Mersin",
        "TR63": "Hatay, Kahramanmaraş, Osmaniye",
        "TR71": "Kırıkkale, Aksaray, Niğde, Nevşehir, Kırşehir",
        "TR72": "Kayseri, Sivas, Yozgat",
        "TR81": "Zonguldak, Karabük, Bartın",
        "TR82": "Kastamonu, Çankırı, Sinop",
        "TR83": "Samsun, Tokat, Çorum, Amasya",
        "TR90": "Trabzon, Ordu, Giresun, Rize, Artvin, Gümüşhane",
        "TRA1": "Erzurum, Erzincan, Bayburt",
        "TRA2": "Ağrı, Kars, Iğdır, Ardahan",
        "TRB1": "Malatya, Elazığ, Bingöl, Tunceli",
        "TRB2": "Van, Muş, Bitlis, Hakkari",
        "TRC1": "Gaziantep, Adıyaman, Kilis",
        "TRC2": "Şanlıurfa, Diyarbakır",
        "TRC3": "Mardin, Batman, Şırnak, Siirt",
    },
    rent_index_source="none",          # no separate rent index — spread off CPI
    default_index_ticker="XU100.IS",
    default_index_name="BIST 100",

    # ── Planning inputs ──
    # These were global constants in assumptions.py until US and DE arrived
    # and made it obvious they were Turkish facts all along.
    mortgage_rate_pct=39.0,
    mortgage_term_years=10,
    transfer_tax_pct=4.0,       # tapu harcı — legally 2/2, buyer often absorbs all
    agency_commission_pct=2.0,  # capped per side by regulation, VAT on top
    vat_pct=20.0,
    annual_upkeep_pct=1.0,
    gross_rental_yield=0.05,
    # ~20% down on a modest flat plus 4% deed fee and agency commission.
    property_entry_threshold=1_000_000.0,
    # TCMB's national unit price was 53,887 TL/m² in 2026-Q3; a 100 m² home
    # is the usual unit TÜİK sales statistics describe.
    max_payment_to_income=0.45,
    practice_budget=100_000.0,
    typical_home={"source": "evds", "source_name": "TCMB", "series": "TP.BIRIMFIYAT.TR", "m2": 100,
                  "fallback": 5_400_000.0, "as_of": "2026-09"},
    # TCMB's published monthly ceiling on TRY card balances. Revised
    # periodically, so shown as an assumption and never as the statutory rate.
    card_monthly_rate_pct=4.25,
    material_debt=5_000.0,
    position_bands=((75_000.0, 3), (200_000.0, 4)),
    housing_real_spread_pct=0.0,
    rent_real_spread_pct=0.0,
    portfolio_real_spread_pct=3.0,
    inflation_fallback_pct=40.0,

    # Stated explicitly rather than inherited from the shared file, so all
    # three markets describe themselves. These are the assets Türkiye has
    # always been offered: local equities first, then foreign ETFs, which a
    # Turkish broker can reach only with overseas-market access — a caveat the
    # first-investment guide spells out.
    asset_universe=[
        {"ticker": "XU100.IS", "name": "BIST 100", "category": "stocks", "overlap": "equity_tr"},
        {"ticker": "SPY", "name": "S&P 500 ETF", "category": "stocks", "overlap": "equity_us"},
        {"ticker": "QQQ", "name": "Nasdaq 100 ETF", "category": "stocks", "overlap": "equity_us"},
        {"ticker": "GLD", "name": "Gold ETF", "category": "gold"},
    ],
    explorer_stocks=[
        {"ticker": "AEFES.IS", "name": "Anadolu Efes", "sector": "consumer_staples"},
        {"ticker": "AKBNK.IS", "name": "Akbank", "sector": "financials"},
        {"ticker": "ARCLK.IS", "name": "Arçelik", "sector": "consumer_discretionary"},
        {"ticker": "ASELS.IS", "name": "Aselsan", "sector": "industrials"},
        {"ticker": "BIMAS.IS", "name": "BİM", "sector": "consumer_staples"},
        {"ticker": "EKGYO.IS", "name": "Emlak Konut GYO", "sector": "real_estate"},
        {"ticker": "ENKAI.IS", "name": "Enka İnşaat", "sector": "industrials"},
        {"ticker": "EREGL.IS", "name": "Ereğli Demir ve Çelik", "sector": "materials"},
        {"ticker": "FROTO.IS", "name": "Ford Otosan", "sector": "consumer_discretionary"},
        {"ticker": "GARAN.IS", "name": "Garanti BBVA", "sector": "financials"},
        {"ticker": "ISCTR.IS", "name": "Türkiye İş Bankası", "sector": "financials"},
        {"ticker": "KCHOL.IS", "name": "Koç Holding", "sector": "conglomerate"},
        {"ticker": "KRDMD.IS", "name": "Kardemir", "sector": "materials"},
        {"ticker": "MGROS.IS", "name": "Migros", "sector": "consumer_staples"},
        {"ticker": "PETKM.IS", "name": "Petkim", "sector": "materials"},
        {"ticker": "PGSUS.IS", "name": "Pegasus", "sector": "industrials"},
        {"ticker": "SAHOL.IS", "name": "Sabancı Holding", "sector": "conglomerate"},
        {"ticker": "SISE.IS", "name": "Şişecam", "sector": "materials"},
        {"ticker": "TAVHL.IS", "name": "TAV Havalimanları", "sector": "industrials"},
        {"ticker": "TCELL.IS", "name": "Turkcell", "sector": "communication"},
        {"ticker": "THYAO.IS", "name": "Türk Hava Yolları", "sector": "industrials"},
        {"ticker": "TOASO.IS", "name": "Tofaş", "sector": "consumer_discretionary"},
        {"ticker": "TTKOM.IS", "name": "Türk Telekom", "sector": "communication"},
        {"ticker": "TUPRS.IS", "name": "Tüpraş", "sector": "energy"},
        {"ticker": "YKBNK.IS", "name": "Yapı Kredi", "sector": "financials"},
    ],
    explorer_as_of="2026-11",
    # BIST 100 is published as a PRICE index on the data source and no
    # total-return version is available there, so Turkish companies are
    # measured on prices too — dividends excluded on both sides, and the
    # page says so.
    explorer_benchmark={"ticker": "XU100.IS", "total_return": False},
    role_alternatives={
        "GLD": [{"ticker": "IAU", "name": "iShares Gold Trust"}],
        "BND": [{"ticker": "AGG", "name": "iShares Core U.S. Aggregate Bond ETF"},
                {"ticker": "IEF", "name": "iShares 7-10 Year Treasury Bond ETF"}],
        "BIL": [{"ticker": "SHV", "name": "iShares 0-1 Year Treasury Bond ETF"}],
    },
    asset_classes=[
        {"key": "cash", "ticker": None, "currency": "TRY", "total_return": True},
        {"key": "tbill", "ticker": "BIL", "currency": "USD", "total_return": True, "yield_ticker": "^IRX"},
        {"key": "short_bond", "ticker": "SHY", "currency": "USD", "total_return": True},
        {"key": "bonds", "ticker": "BND", "currency": "USD", "total_return": True},
        {"key": "long_bond", "ticker": "TLT", "currency": "USD", "total_return": True, "yield_ticker": "^TNX"},
        {"key": "gold", "ticker": "GLD", "currency": "USD", "total_return": True},
        {"key": "real_estate", "ticker": "VNQ", "currency": "USD", "total_return": True},
        # BIST 100 is a price index on the data source; no total-return
        # version is available, so this row excludes dividends and says so.
        {"key": "equity_home", "ticker": "XU100.IS", "currency": "TRY", "total_return": False},
        {"key": "equity_us", "ticker": "SPY", "currency": "USD", "total_return": True},
        {"key": "crypto", "ticker": "BTC-USD", "currency": "USD", "total_return": True},
    ],
    reit_assets=[
        {"ticker": "VNQ", "name": "Vanguard Real Estate ETF", "category": "reit"},
        {"ticker": "SCHH", "name": "Schwab US REIT ETF", "category": "reit"},
    ],

    news_feeds=[
        "https://www.aa.com.tr/tr/rss/default?cat=ekonomi",
        "https://www.bloomberght.com/rss",
    ],

    example_ticker="THYAO.IS",
    example_asset_name="Gölbaşı arsa",
    area_kind="province",
    example_district="Lüleburgaz",
    example_locality="Emirali",

    listing_sites=[
        ListingSite("Sahibinden", "https://www.sahibinden.com/arama?query_text={query}"),
        ListingSite("Emlakjet", "https://www.emlakjet.com/arama/?q={query}"),
    ],

    transfer_cost_note={
        "tr": "Tapu harcının tamamının alıcıya yazılması yaygın piyasa uygulamasına dayanan bir varsayımdır; kanunen yarısı satıcıya aittir ve taraflar farklı anlaşabilir.",
        "en": "Charging the buyer the whole title deed fee is an assumption based on common market practice; by law half belongs to the seller, and the parties may agree otherwise.",
        "de": "Dem Käufer die gesamte Grundbuchgebühr zuzurechnen ist eine Annahme aus der üblichen Marktpraxis; gesetzlich entfällt die Hälfte auf den Verkäufer, und die Parteien können es anders vereinbaren.",
    },

    regulator="SPK (Sermaye Piyasası Kurulu)",
    broker_note={
        "tr": (
            "Hisse/fon almak için SPK lisanslı bir aracı kurumda hesap gerekir "
            "(ör. banka aracı kurumları veya dijital aracılar). Hesap açılışı "
            "çoğunlukla uzaktan kimlik doğrulama ile aynı gün tamamlanır. "
            "Yurtdışı borsalarda işlem gören ETF'ler için kurumun yurtdışı "
            "piyasa hizmeti vermesi gerekir; bu ayrı bir başvuru ve döviz "
            "dönüşümü ister."
        ),
        "en": (
            "Buying stocks or funds requires an account at a brokerage licensed "
            "by the Turkish regulator; most open the same day with remote "
            "identity verification. ETFs listed on foreign exchanges need a "
            "broker offering overseas market access, which is a separate "
            "application and involves currency conversion."
        ),
        "de": (
            "Für Aktien und Fonds brauchst du ein Konto bei einem in der Türkei "
            "lizenzierten Broker; die Eröffnung erfolgt meist am selben Tag per "
            "Fern-Identifikation. Für ETFs an ausländischen Börsen muss der "
            "Broker Auslandsmärkte anbieten; das erfordert einen separaten "
            "Antrag und einen Währungsumtausch."
        ),
    },
    tax_note={
        "tr": (
            "Vergilendirme, varlık türüne ve edinim tarihine göre değişir; "
            "kurallar zaman içinde güncellenir. Gayrimenkulde tapu harcı alım "
            "anında doğar, satış hâlinde ise değer artış kazancı vergisi "
            "gündeme gelebilir. Hesaplamalarımız evde oturmaya/varlığı elde "
            "tutmaya devam ettiğin varsayımına dayanır ve satış vergilerini "
            "içermez. Kendi durumun için güncel mevzuata veya bir mali "
            "müşavire başvur."
        ),
        "en": (
            "Taxation depends on the asset type and the acquisition date, and "
            "the rules are periodically updated. Property purchases trigger a "
            "title deed fee, and a sale may trigger capital gains tax. Our "
            "calculations assume you keep living in the home or holding the "
            "asset, so they exclude sale taxes. Confirm your own situation "
            "against current rules or with a tax professional."
        ),
        "de": (
            "Die Besteuerung hängt von der Anlageart und vom Erwerbsdatum ab, "
            "und die Regeln werden regelmäßig angepasst. Beim Immobilienkauf "
            "fällt eine Grundbuchgebühr an, beim Verkauf kann eine "
            "Wertzuwachssteuer entstehen. Unsere Berechnungen gehen davon aus, "
            "dass du wohnen bleibst bzw. hältst, und enthalten keine "
            "Verkaufssteuern. Kläre deine Situation fachlich ab."
        ),
    },
    fear_options={
        "param_eriyor": {
            "tr": "Satın alma gücünün azalması",
            "en": "Losing purchasing power",
            "de": "Verlust an Kaufkraft",
        },
        "kandirilirim": {
            "tr": "Güvenilir olmayan yönlendirmeler",
            "en": "Unreliable platforms or advice",
            "de": "Unseriöse Anbieter oder Empfehlungen",
        },
        "anlamiyorum": {
            "tr": "Finansal kavramlara yabancılık",
            "en": "Unfamiliarity with financial terms",
            "de": "Fehlende Vertrautheit mit Finanzbegriffen",
        },
        "batiririm": {
            "tr": "Yanlış kararla sermaye kaybı",
            "en": "Capital loss from a wrong decision",
            "de": "Kapitalverlust durch eine Fehlentscheidung",
        },
    },
)
