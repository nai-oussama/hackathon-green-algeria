/**
 * GREEN VISION: i18n dictionary (EN / FR / AR) + number formatting helpers.
 * - `translations`  : UI labels
 * - `planTexts`     : localized AI action plan templates (one per project type)
 * - `contextTexts`  : localized Algerian institutional context messages
 */

export const LANGUAGES = [
  { code: "en", label: "EN" },
  { code: "fr", label: "FR" },
  { code: "ar", label: "AR" },
];

export const translations = {
  en: {
    appName: "GREEN VISION",
    tagline: "Geo-AI decision platform for 69 wilayas",
    language: "Language",
    exportPdf: "Export PDF report",
    siteA: "Site A",
    siteB: "Site B",
    analysing: "Analysing site…",
    loading: "Fetching live data",
    emptyTitle: "Pick a site to analyse",
    emptyText:
      "Click anywhere inside Algeria, or start with a demo site. Live climate readings, suitability scores and an action plan will appear here.",
    errorTitle: "Analysis failed",
    retry: "Retry",
    liveBadge: "LIVE SATELLITE DATA",
    cachedBadge: "CACHED DEMO DATA",
    liveStripTitle: "Live climate readings",
    liveStripNote: "Open-Meteo forecast, 7-day mean. Updated {time}.",
    cachedStripNote: "Open-Meteo unreachable. Showing cached readings from {place}.",
    maxTemp: "Max temp",
    solarRad: "Solar rad.",
    wind100: "Wind 100 m",
    humidity: "Humidity",
    rain7: "Rain 7 d",
    scoresTitle: "Suitability scores",
    solar: "Solar & agrivoltaics",
    wind: "Wind energy",
    water: "Water / drought shield",
    fire: "Wildfire & heat risk",
    solarShort: "Solar",
    windShort: "Wind",
    waterShort: "Water",
    safety: "Fire safety",
    riskNote: "For wildfire & heat, a higher score means more danger.",
    ratingExcellent: "Excellent",
    ratingGood: "Good",
    ratingModerate: "Moderate",
    ratingLow: "Low",
    riskSevere: "Severe",
    riskHigh: "High",
    riskModerate: "Moderate",
    riskLow: "Low",
    budgetTitle: "What-if budget simulator",
    budgetLabel: "Investment budget",
    capacity: "Capacity",
    techSolar: "solar PV",
    techWind: "wind",
    homes: "Homes powered",
    jobs: "Jobs created",
    gasSaved: "Gas saved / yr",
    co2Saved: "CO₂ avoided / yr",
    payback: "Payback",
    land: "Land used",
    reforested: "Reforested",
    yearsShort: "yrs",
    mw: "MW",
    gwh: "GWh",
    ha: "ha",
    tons: "t",
    m3: "m³",
    assumptions:
      "Assumes a {cf}% capacity factor, 104 m³ of gas and 0.55 t of CO₂ avoided per MWh, 2.4 MWh per household per year.",
    projectionTitle: "2026–2035 impact projection",
    targetYear: "Target year",
    cumulativeCo2: "Cumulative CO₂ offset",
    cumulativeEnergy: "Cumulative energy",
    annualEnergy: "Annual energy",
    byYear: "by {year}",
    planTitle: "AI action plan",
    recommended: "Recommended project",
    confidence: "Confidence",
    confidenceHigh: "High, based on live data",
    confidenceMedium: "Medium, based on cached data",
    contextTitle: "Algerian context",
    roadmapTitle: "Execution roadmap",
    compareTitle: "Site A vs site B",
    compareWaiting: "Click the map to place site B and unlock the comparison.",
    metric: "Metric",
    winner: "Winner",
    tie: "Tie",
    overall: "Best overall",
    clearB: "Clear site B",
    compareMode: "Compare",
    layersTitle: "Layers",
    layerEnergy: "Clean energy & agrivoltaics",
    layerWater: "Water & drought shield",
    layerMinistry: "Ministry plug-in (Sonelgaz grid / ANRH water)",
    ministryTitle: "Ministry GIS plug-in ready",
    ministryText:
      "Load private GeoJSON layers (Sonelgaz HV grid, ANRH wells and dams) through the plug-in slot. The dashed corridor and sample point are illustrative.",
    presets: "Quick jump",
    outsideAlgeria: "That point is outside Algeria. Click inside the national border.",
    clickHint: "Click the map to analyse any point",
    clickHintB: "Compare mode: click the map to place site B",
    zones: {
      sahara: "Saharan",
      oasis: "Pre-Saharan oasis",
      steppe: "High plateaus, Barrage Vert belt",
      tell: "Coastal Tell",
      tellForest: "Tell forest belt",
    },
    presetTags: {
      adrar: "Sahara solar",
      algiers: "Coastal urban",
      tizi: "Forest / wildfire",
      ghardaia: "Oasis / water",
      biskra: "Agrivoltaics",
    },
    tips: {
      solar: "Solar hotspot",
      wind: "Wind corridor",
      agri: "Agrivoltaic farming zone",
      aquifer: "North-Western Sahara Aquifer System",
      dam: "Dam",
      desal: "Desalination plant",
      transfer: "In Salah to Tamanrasset water transfer",
      grid: "Illustrative HV corridor, replace with Sonelgaz GeoJSON",
      plugin: "Sample plug-in feature (GeoJSON)",
    },
    reportTitle: "Site assessment report",
    reportGenerated: "Generated {date}",
    reportFooter:
      "GREEN VISION. Scores computed from Open-Meteo data by a deterministic engine. Confirm with field surveys before investment.",
    coordinates: "Coordinates",
    zone: "Climate zone",
    value: "Value",
    score: "Score",
    engineLocal: "Local deterministic engine v1",
    engineBackend: "FastAPI backend",
    dataCredits: "Data: Open-Meteo, OpenStreetMap Nominatim, Esri",
    dzd: "DZD",
    panelTitle: "Site analysis",
    wilaya: "Wilaya",
    wilayasCount: "69 wilayas",
    country: "Algeria",
    searchPlaceholder: "Search a wilaya, commune or coordinates",
    searchWilaya: "Wilaya",
    searchCommune: "Commune",
    communesWord: "communes",
    searchCoords: "Coordinates",
    searchPlace: "Place",
    searchNoResults: "No match in the 69 wilayas and 1,541 communes.",
    searchOnline: "Search other places (OpenStreetMap)",
    searchSearching: "Searching…",
    searchOutside: "These coordinates are outside Algeria.",
    searchClear: "Clear search",
    legendTitle: "Legend",
  },

  fr: {
    appName: "GREEN VISION",
    tagline: "Plateforme Geo-IA d'aide à la décision pour 69 wilayas",
    language: "Langue",
    exportPdf: "Exporter le rapport PDF",
    siteA: "Site A",
    siteB: "Site B",
    analysing: "Analyse du site…",
    loading: "Récupération des données",
    emptyTitle: "Choisissez un site à analyser",
    emptyText:
      "Cliquez n'importe où en Algérie ou commencez par un site de démonstration. Mesures climatiques en direct, scores et plan d'action s'afficheront ici.",
    errorTitle: "Échec de l'analyse",
    retry: "Réessayer",
    liveBadge: "DONNÉES SATELLITE EN DIRECT",
    cachedBadge: "DONNÉES DÉMO EN CACHE",
    liveStripTitle: "Mesures climatiques en direct",
    liveStripNote: "Prévisions Open-Meteo, moyenne sur 7 jours. Mis à jour à {time}.",
    cachedStripNote: "Open-Meteo injoignable. Données en cache de {place}.",
    maxTemp: "Temp. max",
    solarRad: "Rayonnement",
    wind100: "Vent 100 m",
    humidity: "Humidité",
    rain7: "Pluie 7 j",
    scoresTitle: "Scores d'aptitude",
    solar: "Solaire & agrivoltaïsme",
    wind: "Énergie éolienne",
    water: "Eau / bouclier sécheresse",
    fire: "Risque incendie & chaleur",
    solarShort: "Solaire",
    windShort: "Éolien",
    waterShort: "Eau",
    safety: "Sécurité incendie",
    riskNote: "Pour l'incendie et la chaleur, un score élevé signifie plus de danger.",
    ratingExcellent: "Excellent",
    ratingGood: "Bon",
    ratingModerate: "Moyen",
    ratingLow: "Faible",
    riskSevere: "Sévère",
    riskHigh: "Élevé",
    riskModerate: "Modéré",
    riskLow: "Faible",
    budgetTitle: "Simulateur budgétaire",
    budgetLabel: "Budget d'investissement",
    capacity: "Puissance",
    techSolar: "solaire PV",
    techWind: "éolien",
    homes: "Foyers alimentés",
    jobs: "Emplois créés",
    gasSaved: "Gaz économisé / an",
    co2Saved: "CO₂ évité / an",
    payback: "Retour sur invest.",
    land: "Surface",
    reforested: "Reboisé",
    yearsShort: "ans",
    mw: "MW",
    gwh: "GWh",
    ha: "ha",
    tons: "t",
    m3: "m³",
    assumptions:
      "Hypothèses : facteur de charge {cf} %, 104 m³ de gaz et 0,55 t de CO₂ évités par MWh, 2,4 MWh par foyer et par an.",
    projectionTitle: "Projection d'impact 2026–2035",
    targetYear: "Année cible",
    cumulativeCo2: "CO₂ compensé cumulé",
    cumulativeEnergy: "Énergie cumulée",
    annualEnergy: "Énergie annuelle",
    byYear: "d'ici {year}",
    planTitle: "Plan d'action IA",
    recommended: "Projet recommandé",
    confidence: "Fiabilité",
    confidenceHigh: "Élevée, données en direct",
    confidenceMedium: "Moyenne, données en cache",
    contextTitle: "Contexte algérien",
    roadmapTitle: "Feuille de route",
    compareTitle: "Site A vs site B",
    compareWaiting: "Cliquez sur la carte pour placer le site B et lancer la comparaison.",
    metric: "Critère",
    winner: "Gagnant",
    tie: "Égalité",
    overall: "Meilleur global",
    clearB: "Retirer le site B",
    compareMode: "Comparer",
    layersTitle: "Couches",
    layerEnergy: "Énergie propre & agrivoltaïsme",
    layerWater: "Eau & bouclier sécheresse",
    layerMinistry: "Module ministère (réseau Sonelgaz / eau ANRH)",
    ministryTitle: "Module SIG ministériel prêt",
    ministryText:
      "Chargez des couches GeoJSON privées (réseau HT Sonelgaz, forages et barrages ANRH) via l'emplacement prévu. Le corridor en pointillés et le point d'exemple sont illustratifs.",
    presets: "Accès rapide",
    outsideAlgeria: "Ce point est hors d'Algérie. Cliquez à l'intérieur des frontières.",
    clickHint: "Cliquez sur la carte pour analyser un point",
    clickHintB: "Mode comparaison : cliquez pour placer le site B",
    zones: {
      sahara: "Saharien",
      oasis: "Oasis présaharienne",
      steppe: "Hauts plateaux, ceinture du Barrage Vert",
      tell: "Tell côtier",
      tellForest: "Ceinture forestière du Tell",
    },
    presetTags: {
      adrar: "Solaire saharien",
      algiers: "Urbain côtier",
      tizi: "Forêt / incendie",
      ghardaia: "Oasis / eau",
      biskra: "Agrivoltaïsme",
    },
    tips: {
      solar: "Gisement solaire",
      wind: "Couloir éolien",
      agri: "Zone agricole agrivoltaïque",
      aquifer: "Système aquifère du Sahara septentrional",
      dam: "Barrage",
      desal: "Station de dessalement",
      transfer: "Transfert d'eau In Salah – Tamanrasset",
      grid: "Corridor HT illustratif, à remplacer par le GeoJSON Sonelgaz",
      plugin: "Exemple d'entité importée (GeoJSON)",
    },
    reportTitle: "Rapport d'évaluation du site",
    reportGenerated: "Généré le {date}",
    reportFooter:
      "GREEN VISION. Scores calculés à partir des données Open-Meteo par un moteur déterministe. À confirmer par des études de terrain avant tout investissement.",
    coordinates: "Coordonnées",
    zone: "Zone climatique",
    value: "Valeur",
    score: "Score",
    engineLocal: "Moteur déterministe local v1",
    engineBackend: "Backend FastAPI",
    dataCredits: "Données : Open-Meteo, OpenStreetMap Nominatim, Esri",
    dzd: "DA",
    panelTitle: "Analyse du site",
    wilaya: "Wilaya",
    wilayasCount: "69 wilayas",
    country: "Algérie",
    searchPlaceholder: "Rechercher une wilaya, une commune ou des coordonnées",
    searchWilaya: "Wilaya",
    searchCommune: "Commune",
    communesWord: "communes",
    searchCoords: "Coordonnées",
    searchPlace: "Lieu",
    searchNoResults: "Aucun résultat parmi les 69 wilayas et 1 541 communes.",
    searchOnline: "Chercher d'autres lieux (OpenStreetMap)",
    searchSearching: "Recherche…",
    searchOutside: "Ces coordonnées sont hors d'Algérie.",
    searchClear: "Effacer la recherche",
    legendTitle: "Légende",
  },

  ar: {
    appName: "GREEN VISION",
    tagline: "منصة قرار بالذكاء الاصطناعي الجغرافي لـ 69 ولاية",
    language: "اللغة",
    exportPdf: "تصدير تقرير PDF",
    siteA: "الموقع أ",
    siteB: "الموقع ب",
    analysing: "جارٍ تحليل الموقع…",
    loading: "جارٍ جلب البيانات المباشرة",
    emptyTitle: "اختر موقعاً لتحليله",
    emptyText:
      "انقر على أي نقطة داخل الجزائر أو ابدأ بأحد مواقع العرض. ستظهر هنا القراءات المناخية المباشرة ودرجات الملاءمة وخطة العمل.",
    errorTitle: "فشل التحليل",
    retry: "إعادة المحاولة",
    liveBadge: "بيانات أقمار صناعية مباشرة",
    cachedBadge: "بيانات عرض مخزّنة",
    liveStripTitle: "قراءات مناخية مباشرة",
    liveStripNote: "توقعات Open-Meteo، متوسط 7 أيام. آخر تحديث {time}.",
    cachedStripNote: "تعذّر الوصول إلى Open-Meteo. عرض قراءات مخزّنة لـ {place}.",
    maxTemp: "الحرارة القصوى",
    solarRad: "الإشعاع الشمسي",
    wind100: "الرياح على 100 م",
    humidity: "الرطوبة",
    rain7: "أمطار 7 أيام",
    scoresTitle: "درجات الملاءمة",
    solar: "الطاقة الشمسية والزراعة الكهروضوئية",
    wind: "طاقة الرياح",
    water: "المياه / درع الجفاف",
    fire: "خطر الحرائق والحرارة",
    solarShort: "شمسية",
    windShort: "رياح",
    waterShort: "مياه",
    safety: "السلامة من الحرائق",
    riskNote: "بالنسبة للحرائق والحرارة، الدرجة الأعلى تعني خطراً أكبر.",
    ratingExcellent: "ممتاز",
    ratingGood: "جيد",
    ratingModerate: "متوسط",
    ratingLow: "ضعيف",
    riskSevere: "شديد",
    riskHigh: "مرتفع",
    riskModerate: "متوسط",
    riskLow: "منخفض",
    budgetTitle: "محاكي الميزانية",
    budgetLabel: "ميزانية الاستثمار",
    capacity: "القدرة",
    techSolar: "كهروضوئية",
    techWind: "رياح",
    homes: "منازل مزوّدة",
    jobs: "مناصب شغل",
    gasSaved: "غاز موفَّر / سنة",
    co2Saved: "CO₂ متجنَّب / سنة",
    payback: "استرداد الاستثمار",
    land: "المساحة",
    reforested: "مساحة مُشجَّرة",
    yearsShort: "سنة",
    mw: "م.واط",
    gwh: "ج.واط.س",
    ha: "هكتار",
    tons: "طن",
    m3: "م³",
    assumptions:
      "الافتراضات: معامل قدرة {cf}%، و104 م³ من الغاز و0.55 طن من CO₂ متجنَّبة لكل ميغاواط ساعي، و2.4 ميغاواط ساعي لكل أسرة سنوياً.",
    projectionTitle: "توقعات الأثر 2026–2035",
    targetYear: "السنة المستهدفة",
    cumulativeCo2: "CO₂ المعوَّض تراكمياً",
    cumulativeEnergy: "الطاقة التراكمية",
    annualEnergy: "الطاقة السنوية",
    byYear: "بحلول {year}",
    planTitle: "خطة العمل بالذكاء الاصطناعي",
    recommended: "المشروع الموصى به",
    confidence: "مستوى الثقة",
    confidenceHigh: "مرتفع، بيانات مباشرة",
    confidenceMedium: "متوسط، بيانات مخزّنة",
    contextTitle: "السياق الجزائري",
    roadmapTitle: "خارطة التنفيذ",
    compareTitle: "الموقع أ مقابل الموقع ب",
    compareWaiting: "انقر على الخريطة لوضع الموقع ب وبدء المقارنة.",
    metric: "المعيار",
    winner: "الأفضل",
    tie: "تعادل",
    overall: "الأفضل إجمالاً",
    clearB: "إزالة الموقع ب",
    compareMode: "مقارنة",
    layersTitle: "الطبقات",
    layerEnergy: "الطاقة النظيفة والزراعة الكهروضوئية",
    layerWater: "المياه ودرع الجفاف",
    layerMinistry: "وحدة الوزارة (شبكة سونلغاز / مياه ANRH)",
    ministryTitle: "وحدة نظم المعلومات الجغرافية الوزارية جاهزة",
    ministryText:
      "حمّل طبقات GeoJSON خاصة (شبكة سونلغاز عالية التوتر، آبار وسدود ANRH) عبر منفذ الإضافات. الممر المتقطع والنقطة النموذجية للتوضيح فقط.",
    presets: "انتقال سريع",
    outsideAlgeria: "هذه النقطة خارج الجزائر. انقر داخل الحدود الوطنية.",
    clickHint: "انقر على الخريطة لتحليل أي نقطة",
    clickHintB: "وضع المقارنة: انقر لوضع الموقع ب",
    zones: {
      sahara: "صحراوي",
      oasis: "واحة شبه صحراوية",
      steppe: "الهضاب العليا، حزام السد الأخضر",
      tell: "التل الساحلي",
      tellForest: "الحزام الغابي للتل",
    },
    presetTags: {
      adrar: "طاقة شمسية صحراوية",
      algiers: "حضري ساحلي",
      tizi: "غابات / حرائق",
      ghardaia: "واحة / مياه",
      biskra: "زراعة كهروضوئية",
    },
    tips: {
      solar: "منطقة إشعاع شمسي عالٍ",
      wind: "ممر رياح",
      agri: "منطقة زراعة كهروضوئية",
      aquifer: "نظام المياه الجوفية للصحراء الشمالية",
      dam: "سد",
      desal: "محطة تحلية",
      transfer: "تحويل المياه عين صالح – تمنراست",
      grid: "ممر توتر عالٍ توضيحي، يُستبدل بملف GeoJSON من سونلغاز",
      plugin: "عنصر إضافة نموذجي (GeoJSON)",
    },
    reportTitle: "تقرير تقييم الموقع",
    reportGenerated: "أُنشئ في {date}",
    reportFooter:
      "GREEN VISION. الدرجات محسوبة من بيانات Open-Meteo بمحرك حتمي. يجب التأكد بدراسات ميدانية قبل الاستثمار.",
    coordinates: "الإحداثيات",
    zone: "المنطقة المناخية",
    value: "القيمة",
    score: "الدرجة",
    engineLocal: "محرك حتمي محلي v1",
    engineBackend: "خادم FastAPI",
    dataCredits: "البيانات: Open-Meteo، OpenStreetMap Nominatim، Esri",
    dzd: "دج",
    panelTitle: "تحليل الموقع",
    wilaya: "ولاية",
    wilayasCount: "69 ولاية",
    country: "الجزائر",
    searchPlaceholder: "ابحث عن ولاية أو بلدية أو إحداثيات",
    searchWilaya: "ولاية",
    searchCommune: "بلدية",
    communesWord: "بلدية",
    searchCoords: "إحداثيات",
    searchPlace: "مكان",
    searchNoResults: "لا نتيجة ضمن 69 ولاية و1541 بلدية.",
    searchOnline: "البحث عن أماكن أخرى (OpenStreetMap)",
    searchSearching: "جارٍ البحث…",
    searchOutside: "هذه الإحداثيات خارج الجزائر.",
    searchClear: "مسح البحث",
    legendTitle: "مفتاح الخريطة",
  },
};

/* ------------------------------------------------------------------ */
/* AI action plan templates                                            */
/* ------------------------------------------------------------------ */

export const planTexts = {
  en: {
    durations: ["Months 0–6", "Months 6–18", "Months 18–36"],
    SOLAR_FARM: {
      title: "Utility-scale solar PV farm",
      rationale:
        "{name} receives {radiation} MJ/m² of sunlight per day under mostly clear skies. Flat, open land makes it ideal for large ground-mounted PV feeding Algeria's 15,000 MW renewable programme.",
      steps: [
        "Run a 12-month ground irradiance campaign and secure land with the wilaya state-domain services.",
        "Tender an EPC contract for single-axis tracking PV with robotic dry cleaning against sand.",
        "Connect to the Sonelgaz grid and commission the plant in phased 20 MW blocks.",
      ],
    },
    AGRIVOLTAICS: {
      title: "Agrivoltaic farm (solar panels + crops)",
      rationale:
        "{name} combines strong sun ({radiation} MJ/m² per day) with active farming. Elevated panels cut evaporation and heat stress on crops while powering irrigation pumps.",
      steps: [
        "Select pilot plots with local farmers and map groundwater levels with ANRH.",
        "Install elevated PV (3 m or more) over date palms, vegetables or fodder with drip irrigation.",
        "Scale up to cooperative clusters and sell surplus power to Sonelgaz.",
      ],
    },
    WIND_FARM: {
      title: "Onshore wind farm",
      rationale:
        "{name} records average winds of {wind} km/h at 100 m, above the threshold for bankable wind turbines. Wind output complements solar at night and in winter.",
      steps: [
        "Install a 100 m met mast for a 12-month wind resource audit.",
        "Micro-site 3–4 MW turbines away from dunes, oases and bird corridors.",
        "Pair with battery storage and connect to the nearest Sonelgaz substation.",
      ],
    },
    FOREST_SHIELD: {
      title: "Forest shield: wildfire prevention and reforestation",
      rationale:
        "{name} sits in the Tell forest belt, where summer heat and dry winds drive major wildfires. Protecting and restoring cork oak and pine forests comes first, with solar power for monitoring.",
      steps: [
        "Deploy solar-powered smoke and heat sensors linked to Protection Civile control rooms.",
        "Clear firebreaks and replant burned slopes with fire-resistant native species.",
        "Train local volunteer brigades and run drone patrols from July to September.",
      ],
    },
    URBAN_ROOFTOP: {
      title: "Urban rooftop solar and water efficiency",
      rationale:
        "{name} is a dense coastal area with little open land. Rooftop PV on public buildings and smart water metering deliver the fastest returns.",
      steps: [
        "Audit the roofs of schools, hospitals and administrations with the APC.",
        "Install rooftop PV with net metering and smart water meters on public sites.",
        "Extend to residential buildings through green credit for households.",
      ],
    },
    GREEN_DAM: {
      title: "Barrage Vert restoration with solar pumping",
      rationale:
        "{name} lies in the steppe belt threatened by desertification. Restoring the Green Dam with drought-tolerant trees, irrigated by solar pumps, stops the advance of sand.",
      steps: [
        "Map degraded land and sand encroachment with the Directorate General of Forests (DGF).",
        "Plant Aleppo pine, acacia and Atlas pistachio with solar-powered drip irrigation.",
        "Hand plots over to local cooperatives with pastoral management plans.",
      ],
    },
  },

  fr: {
    durations: ["Mois 0–6", "Mois 6–18", "Mois 18–36"],
    SOLAR_FARM: {
      title: "Centrale solaire photovoltaïque",
      rationale:
        "{name} reçoit {radiation} MJ/m² d'ensoleillement par jour sous un ciel majoritairement dégagé. Le terrain plat et ouvert est idéal pour une grande centrale au sol contribuant au programme national de 15 000 MW renouvelables.",
      steps: [
        "Mener une campagne de mesure d'irradiation de 12 mois et sécuriser le foncier avec les Domaines de la wilaya.",
        "Lancer un appel d'offres EPC pour du PV à suiveur un axe avec nettoyage robotisé à sec.",
        "Raccorder au réseau Sonelgaz et mettre en service par tranches de 20 MW.",
      ],
    },
    AGRIVOLTAICS: {
      title: "Ferme agrivoltaïque (panneaux + cultures)",
      rationale:
        "{name} associe un fort ensoleillement ({radiation} MJ/m² par jour) à une agriculture active. Les panneaux surélevés réduisent l'évaporation et le stress thermique tout en alimentant les pompes d'irrigation.",
      steps: [
        "Choisir des parcelles pilotes avec les agriculteurs et cartographier la nappe avec l'ANRH.",
        "Installer du PV surélevé (3 m ou plus) au-dessus des palmiers, maraîchages ou fourrages avec goutte-à-goutte.",
        "Étendre aux coopératives et vendre le surplus d'électricité à Sonelgaz.",
      ],
    },
    WIND_FARM: {
      title: "Parc éolien terrestre",
      rationale:
        "{name} enregistre des vents moyens de {wind} km/h à 100 m, au-dessus du seuil de rentabilité des éoliennes. L'éolien complète le solaire la nuit et en hiver.",
      steps: [
        "Installer un mât de mesure de 100 m pour un audit de 12 mois.",
        "Implanter des éoliennes de 3–4 MW loin des dunes, oasis et couloirs d'oiseaux.",
        "Associer un stockage par batteries et raccorder au poste Sonelgaz le plus proche.",
      ],
    },
    FOREST_SHIELD: {
      title: "Bouclier forestier : prévention des incendies et reboisement",
      rationale:
        "{name} se situe dans la ceinture forestière du Tell, où la chaleur estivale et les vents secs provoquent de grands incendies. La protection et la restauration des chênaies-lièges et pinèdes sont prioritaires, avec du solaire pour la surveillance.",
      steps: [
        "Déployer des capteurs de fumée et de chaleur solaires reliés à la Protection Civile.",
        "Ouvrir des tranchées pare-feu et replanter les versants brûlés avec des espèces locales résistantes.",
        "Former des brigades de volontaires et organiser des patrouilles de drones de juillet à septembre.",
      ],
    },
    URBAN_ROOFTOP: {
      title: "Solaire en toiture et efficacité hydrique urbaine",
      rationale:
        "{name} est une zone côtière dense avec peu de foncier libre. Le PV en toiture des bâtiments publics et les compteurs d'eau intelligents offrent le retour le plus rapide.",
      steps: [
        "Auditer les toitures des écoles, hôpitaux et administrations avec l'APC.",
        "Installer du PV en toiture avec comptage net et des compteurs d'eau intelligents.",
        "Étendre aux logements via un crédit vert pour les ménages.",
      ],
    },
    GREEN_DAM: {
      title: "Restauration du Barrage Vert avec pompage solaire",
      rationale:
        "{name} se trouve dans la ceinture steppique menacée par la désertification. Restaurer le Barrage Vert avec des essences résistantes à la sécheresse, irriguées par pompage solaire, freine l'avancée du sable.",
      steps: [
        "Cartographier les terres dégradées et l'ensablement avec la Direction générale des forêts (DGF).",
        "Planter pin d'Alep, acacia et pistachier de l'Atlas avec irrigation goutte-à-goutte solaire.",
        "Confier les parcelles aux coopératives locales avec des plans de gestion pastorale.",
      ],
    },
  },

  ar: {
    durations: ["الأشهر 0–6", "الأشهر 6–18", "الأشهر 18–36"],
    SOLAR_FARM: {
      title: "محطة طاقة شمسية كهروضوئية كبرى",
      rationale:
        "يتلقى موقع {name} إشعاعاً شمسياً قدره {radiation} ميغاجول/م² يومياً تحت سماء صافية غالباً. الأرض المنبسطة المفتوحة مثالية لمحطة أرضية كبرى ضمن البرنامج الوطني لـ 15,000 ميغاواط من الطاقات المتجددة.",
      steps: [
        "إجراء حملة قياس للإشعاع لمدة 12 شهراً وتأمين العقار مع مصالح أملاك الدولة للولاية.",
        "إطلاق مناقصة إنجاز لألواح بمتتبع أحادي المحور مع تنظيف آلي جاف ضد الرمال.",
        "الربط بشبكة سونلغاز والتشغيل على دفعات بقدرة 20 ميغاواط.",
      ],
    },
    AGRIVOLTAICS: {
      title: "مزرعة كهروضوئية زراعية (ألواح + محاصيل)",
      rationale:
        "يجمع موقع {name} بين إشعاع شمسي قوي ({radiation} ميغاجول/م² يومياً) ونشاط فلاحي قائم. الألواح المرتفعة تقلل التبخر والإجهاد الحراري للمحاصيل وتشغّل مضخات السقي.",
      steps: [
        "اختيار قطع نموذجية مع الفلاحين ورسم خريطة المياه الجوفية مع الوكالة الوطنية للموارد المائية.",
        "تركيب ألواح مرتفعة (3 م فأكثر) فوق النخيل أو الخضروات أو الأعلاف مع السقي بالتقطير.",
        "التوسع نحو التعاونيات وبيع فائض الكهرباء لسونلغاز.",
      ],
    },
    WIND_FARM: {
      title: "حقل رياح بري",
      rationale:
        "يسجل موقع {name} متوسط رياح قدره {wind} كم/سا على ارتفاع 100 م، وهو فوق عتبة المردودية للتوربينات. طاقة الرياح تكمل الطاقة الشمسية ليلاً وشتاءً.",
      steps: [
        "تركيب صاري قياس بارتفاع 100 م لتدقيق مورد الرياح لمدة 12 شهراً.",
        "توطين توربينات 3–4 ميغاواط بعيداً عن الكثبان والواحات وممرات الطيور.",
        "إضافة تخزين بالبطاريات والربط بأقرب محطة تحويل لسونلغاز.",
      ],
    },
    FOREST_SHIELD: {
      title: "الدرع الغابي: الوقاية من الحرائق وإعادة التشجير",
      rationale:
        "يقع موقع {name} في الحزام الغابي للتل حيث تتسبب حرارة الصيف والرياح الجافة في حرائق كبرى. الأولوية لحماية غابات الفلين والصنوبر وإعادة تأهيلها، مع طاقة شمسية لأنظمة المراقبة.",
      steps: [
        "نشر حساسات دخان وحرارة تعمل بالطاقة الشمسية مرتبطة بغرف عمليات الحماية المدنية.",
        "فتح خنادق مضادة للحرائق وإعادة تشجير المنحدرات المحروقة بأنواع محلية مقاومة.",
        "تكوين فرق متطوعين محلية وتسيير دوريات بالطائرات المسيّرة من جويلية إلى سبتمبر.",
      ],
    },
    URBAN_ROOFTOP: {
      title: "ألواح شمسية على الأسطح ونجاعة مائية حضرية",
      rationale:
        "موقع {name} منطقة ساحلية كثيفة بعقار محدود. الألواح على أسطح المباني العمومية والعدادات الذكية للمياه تحقق أسرع عائد.",
      steps: [
        "جرد أسطح المدارس والمستشفيات والإدارات بالتنسيق مع البلدية.",
        "تركيب ألواح على الأسطح بنظام القياس الصافي وعدادات مياه ذكية في المرافق العمومية.",
        "التوسع إلى المساكن عبر قروض خضراء للأسر.",
      ],
    },
    GREEN_DAM: {
      title: "إعادة تأهيل السد الأخضر مع الضخ الشمسي",
      rationale:
        "يقع موقع {name} في الحزام السهبي المهدد بالتصحر. إعادة تأهيل السد الأخضر بأشجار مقاومة للجفاف تُسقى بمضخات شمسية توقف زحف الرمال.",
      steps: [
        "رسم خريطة الأراضي المتدهورة وزحف الرمال مع المديرية العامة للغابات.",
        "غرس الصنوبر الحلبي والأكاسيا والبطم الأطلسي مع سقي بالتقطير يعمل بالطاقة الشمسية.",
        "تسليم القطع للتعاونيات المحلية مع مخططات تسيير رعوي.",
      ],
    },
  },
};

export const contextTexts = {
  en: {
    grid15000:
      "Fits Algeria's 15,000 MW renewable programme. Connect through the nearest Sonelgaz substation.",
    sktm: "Southern site: feeds the SKTM isolated grid, replacing diesel and gas turbines.",
    barrageVert:
      "Inside the Barrage Vert (Green Dam) belt: eligible for national reforestation funding.",
    fireAlert:
      "Protection Civile alert: high heat and wildfire risk ({fire}%). Plan firebreaks and summer patrols.",
    fireWatch:
      "Protection Civile watch: moderate fire risk ({fire}%). Keep vegetation clear around assets.",
    fireLow: "Fire risk currently low ({fire}%). Re-assess before the July–September season.",
    anrhStress:
      "Water stress (shield {water}%): coordinate with ANRH and use dry panel cleaning and drip irrigation.",
    anrhOk: "Water outlook acceptable (shield {water}%). Register withdrawals with ANRH.",
    odas: "Eligible for ODAS southern agriculture incentives for new farmland.",
  },
  fr: {
    grid15000:
      "S'inscrit dans le programme national de 15 000 MW renouvelables. Raccordement au poste Sonelgaz le plus proche.",
    sktm: "Site du Sud : alimente le réseau isolé SKTM en remplacement des groupes diesel et turbines à gaz.",
    barrageVert:
      "Dans la ceinture du Barrage Vert : éligible au financement national de reboisement.",
    fireAlert:
      "Alerte Protection Civile : risque élevé de chaleur et d'incendie ({fire} %). Prévoir pare-feu et patrouilles estivales.",
    fireWatch:
      "Vigilance Protection Civile : risque d'incendie modéré ({fire} %). Débroussailler autour des installations.",
    fireLow: "Risque d'incendie actuellement faible ({fire} %). Réévaluer avant la saison juillet–septembre.",
    anrhStress:
      "Stress hydrique (bouclier {water} %) : coordonner avec l'ANRH, nettoyage à sec et goutte-à-goutte.",
    anrhOk: "Situation hydrique acceptable (bouclier {water} %). Déclarer les prélèvements à l'ANRH.",
    odas: "Éligible aux incitations de l'ODAS pour les nouvelles terres agricoles du Sud.",
  },
  ar: {
    grid15000:
      "يندرج ضمن البرنامج الوطني لـ 15,000 ميغاواط من الطاقات المتجددة. الربط عبر أقرب محطة تحويل لسونلغاز.",
    sktm: "موقع جنوبي: يغذي الشبكة المعزولة لـ SKTM بدلاً من مولدات الديزل والتوربينات الغازية.",
    barrageVert: "داخل حزام السد الأخضر: مؤهل للتمويل الوطني لإعادة التشجير.",
    fireAlert:
      "إنذار الحماية المدنية: خطر مرتفع للحرارة والحرائق ({fire}%). يجب تخطيط خنادق مضادة للحرائق ودوريات صيفية.",
    fireWatch:
      "يقظة الحماية المدنية: خطر حرائق متوسط ({fire}%). يجب تنظيف الغطاء النباتي حول المنشآت.",
    fireLow: "خطر الحرائق منخفض حالياً ({fire}%). يُعاد التقييم قبل موسم جويلية–سبتمبر.",
    anrhStress:
      "إجهاد مائي (درع {water}%): التنسيق مع الوكالة الوطنية للموارد المائية واعتماد التنظيف الجاف والسقي بالتقطير.",
    anrhOk: "الوضع المائي مقبول (درع {water}%). يجب التصريح بالسحب لدى الوكالة الوطنية للموارد المائية.",
    odas: "مؤهل لتحفيزات ديوان تنمية الزراعة الصحراوية للأراضي الفلاحية الجديدة.",
  },
};

/* ------------------------------------------------------------------ */
/* Helpers                                                             */
/* ------------------------------------------------------------------ */

export function interpolate(template, vars = {}) {
  return String(template).replace(/\{(\w+)\}/g, (_, key) =>
    vars[key] !== undefined && vars[key] !== null ? String(vars[key]) : `{${key}}`
  );
}

export function localeFor(lang) {
  if (lang === "fr") return "fr-FR";
  if (lang === "ar") return "ar-DZ";
  return "en-US";
}

export function formatNumber(value, lang = "en", maximumFractionDigits = 0) {
  if (value === null || value === undefined || !Number.isFinite(value)) return "—";
  return new Intl.NumberFormat(localeFor(lang), { maximumFractionDigits }).format(value);
}

export function formatCompact(value, lang = "en", maximumFractionDigits = 1) {
  if (value === null || value === undefined || !Number.isFinite(value)) return "—";
  return new Intl.NumberFormat(localeFor(lang), {
    notation: "compact",
    maximumFractionDigits,
  }).format(value);
}

export function formatDzd(value, lang = "en") {
  const dict = translations[lang] ?? translations.en;
  return `${formatCompact(value, lang, 2)} ${dict.dzd}`;
}
