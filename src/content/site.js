/**
 * Text of the public pages (landing, about, data, use cases, FAQ, 404)
 * in EN / FR / AR. Facts only come from the project documentation (MAWRED.md) and the code;
 * anything not known yet is marked TODO.
 */

/** Demo sites (same coordinates as the in-app presets). */
export const DEMO_SITES = [
  { id: "adrar", code: "01", lat: 27.87, lon: -0.28, name: { en: "Adrar", fr: "Adrar", ar: "أدرار" } },
  { id: "algiers", code: "16", lat: 36.75, lon: 3.05, name: { en: "Algiers", fr: "Alger", ar: "الجزائر" } },
  { id: "tizi", code: "15", lat: 36.71, lon: 4.05, name: { en: "Tizi Ouzou", fr: "Tizi Ouzou", ar: "تيزي وزو" } },
  { id: "ghardaia", code: "47", lat: 32.49, lon: 3.67, name: { en: "Ghardaïa", fr: "Ghardaïa", ar: "غرداية" } },
  { id: "biskra", code: "07", lat: 34.85, lon: 5.73, name: { en: "Biskra", fr: "Biskra", ar: "بسكرة" } },
];

export const appLink = (lat, lon, lang) => `/app?lat=${lat}&lon=${lon}${lang && lang !== "en" ? `&lang=${lang}` : ""}`;


export const SITE = {
  en: {
    nav: {
      home: "Home",
      about: "About",
      data: "Data & sources",
      useCases: "Use cases",
      faq: "FAQ",
      launch: "Launch the map",
      menu: "Open menu",
      close: "Close menu",
      skip: "Skip to content",
    },
    footer: {
      tagline: "MAWRED (مورد, “resource”): a Geo-AI decision platform for Algeria's 69 wilayas.",
      sourcesTitle: "Data sources",
      sources: "Open-Meteo · NASA POWER · OpenStreetMap Nominatim · Esri · geoBoundaries · Journal officiel (Loi 26-06)",
      disclaimer:
        "Pre-feasibility tool. Scores and estimates are screening indicators, not bankable studies: confirm with field surveys before any investment.",
    },
    meta: {
      home: ["MAWRED · Geo-AI decision platform for Algeria", "Score any site in Algeria's 69 wilayas for solar, wind and water resources, get a recommended green project and a budget estimate, in English, French and Arabic."],
      about: ["About MAWRED", "Why MAWRED exists: one screen to decide where Algeria's resources should go, linked to the national renewable and Barrage Vert programmes."],
      data: ["Data & sources · MAWRED", "Where MAWRED's data comes from, how often it updates, and its honest limits."],
      useCases: ["Use cases · MAWRED", "Three typical analyses: Sahara solar in Adrar, water and solar in the Ghardaïa oases, agrivoltaics in Biskra."],
      faq: ["FAQ · MAWRED", "Answers to common questions about MAWRED."],
      notFound: ["Page not found · MAWRED", "This page does not exist."],
    },
    home: {
      eyebrow: "Geo-AI decision platform · Algeria",
      title: "Know what every place in Algeria can give.",
      tagline:
        "Pick any point in the 69 wilayas. MAWRED reads live climate data, scores its solar, wind and water resources, recommends the best green project and estimates what your budget would deliver.",
      launch: "Launch the map",
      secondary: "How it works",
      howTitle: "How it works",
      steps: [
        { title: "Choose a place", text: "Click the map, search a wilaya, a commune or coordinates, or open a demo site." },
        { title: "Live data is read", text: "Current conditions, the last 2 days and the 3-day forecast, Saharan dust and long-term climate for that exact point." },
        { title: "Resources are scored", text: "Solar, wind and water are scored from 0 to 100 from this live data, with published formulas." },
        { title: "AI suggests a project", text: "An AI designs the project that best fits these resources and simulates your budget; its assistant circles on the map where else it could be done." },
      ],
      demoTitle: "Try a demo site",
      demoText: "Each card opens the live map already set on that site. Results are computed live; nothing is pre-written.",
      openSite: "Open live analysis",
    },
    about: {
      title: "About MAWRED",
      intro:
        "MAWRED (مورد) means “resource”. The platform looks at a place's resources (sun, wind, water, soil and land) and turns them into a clear, explainable recommendation.",
      problemTitle: "The problem",
      problem: [
        "Decisions about renewable energy, water and land are usually made from scattered sources: climate tables, ministry maps, expert reports and rules of thumb.",
        "Comparing two sites, or checking what a budget would really deliver, takes time and specialist knowledge.",
      ],
      visionTitle: "Our vision",
      vision: [
        "One screen that answers a single question for any location in Algeria: what is the best sustainable project to build here, why, and what would it deliver?",
        "Every number is traceable: scores and budget figures come from fixed formulas fed by live data. AI designs the project and writes the plan from these facts, but never changes a score or a number.",
      ],
      programmesTitle: "Linked to national programmes",
      programmes: [
        { title: "15,000 MW renewable programme", text: "Recommendations point to the nearest Sonelgaz connection and size solar and wind capacity in MW." },
        { title: "Barrage Vert (Green Dam)", text: "Sites in the steppe reforestation belt are flagged, and restoration with solar pumping is proposed where water is scarce." },
        { title: "Water security (ANRH)", text: "Each plan states the aquifer system and water-stress level, including fossil-water warnings in the Sahara." },
      ],
    },
    data: {
      title: "Data & sources",
      intro: "What MAWRED reads, how fresh it is, and what it cannot tell you.",
      head: ["Source", "Used for", "Updates"],
      sources: [
        ["Open-Meteo", "Current conditions, last 2 days and 3-day forecast: temperature, radiation, wind at 100 m, humidity, precipitation, soil moisture, evapotranspiration", "Current conditions every 15 minutes; read live at every analysis and re-read every 10 minutes while the map is open"],
        ["Open-Meteo Air Quality (CAMS)", "Saharan dust: aerosol optical depth, which lowers solar output", "Hourly; read live"],
        ["AI planning assistant", "Designs the suggested project, writes the plan and answers questions about it from the live facts", "At each new analysis (results reused for 6 hours, daily usage limit)"],
        ["NASA POWER", "Long-term solar and wind climatology (backend)", "Multi-year averages; stable"],
        ["OpenStreetMap Nominatim", "Place and wilaya names; the “search other places” option", "Live lookup; community-edited map data"],
        ["Esri World Hillshade / Light Gray Canvas", "Basemap tiles", "Maintained by the provider"],
        ["geoBoundaries ADM3 (OpenStreetMap 2021)", "Commune boundaries, merged into the 69 wilayas", "Fixed snapshot (2021)"],
        ["Journal officiel n°25 of 5 April 2026 (Law 26-06)", "Official list of communes per wilaya", "Fixed (2026 division)"],
        ["Public references (Wikipedia, OSS, BGS, press)", "Map layers: dams, desalination plants, aquifer, water transfer", "Entered by hand; static"],
      ],
      limitsTitle: "Honest limits",
      limits: [
        "Scores come from a 5-day window and current conditions (plus long-term climatology on the backend): they are screening indicators, not bankable resource assessments.",
        "Map layers are static reference positions. Only the dams are checked to the exact coordinate; the aquifer outline, transfer route and desalination plants are approximate. The “Ministry plug-in” layer (L3) only holds an illustrative grid line and two sample points until real ministry data is loaded.",
        "The suggested project and the assistant's answers are written by AI from the live facts and can contain mistakes; scores and budget figures are always computed by formulas.",
        "The budget simulator uses fixed average costs, capacity factors and tariffs; real costs depend on the site, the technology and the supplier.",
        "When the assistant shows other places for a project, it compares the 69 wilaya capitals from live data; each circle (about 40 km) marks an area to study, not an exact site.",
        "Wilaya boundaries come from 2021 OpenStreetMap commune data regrouped per the 2026 law; small differences with official cadastral maps are possible. One commune (Menaa, Batna) is missing from the source and was filled in as part of Batna.",
        "MAWRED never shows stored or invented values: without internet it shows a short offline message, and if the live source is down it asks you to try again.",
      ],
    },
    useCases: {
      title: "Use cases",
      intro: "Three typical questions MAWRED answers. Each button opens the live analysis: the results you see are computed at that moment, not pre-written.",
      open: "Open live analysis",
      cases: [
        { id: "adrar", title: "Sahara solar in Adrar", place: "Adrar (01) · Deep Sahara", text: "Is this desert site a good fit for a utility-scale solar farm, and what would a given budget install? See the solar score, the capacity in MW and the gas saved." },
        { id: "ghardaia", title: "Water and solar for the Ghardaïa oases", place: "Ghardaïa (47) · M'zab valley", text: "How can a desert oasis with scarce water make the most of its sun? See the solar and water scores and the project the AI designs for the M'zab valley." },
        { id: "biskra", title: "Agrivoltaics in Biskra", place: "Biskra (07) · Ziban oases", text: "Can panels and crops share the same land here? See the solar and water scores and the agrivoltaic plan." },
      ],
    },
    faq: {
      title: "Frequently asked questions",
      items: [
        ["What is MAWRED?", "A Geo-AI decision-support platform that scores any place in Algeria for solar, wind and water resources, recommends a green project and estimates what a budget would deliver."],
        ["What can the project assistant do?", "It answers your questions about the suggested project and the analysed place, within MAWRED's topics (renewable energy, water, land and the sites on the map). If you ask where else the project could be done, it circles the best-fitting places on the map. The conversation is kept only while the tab is open."],
        ["Where does the data come from?", "Live weather and forecasts from Open-Meteo, Saharan dust from Open-Meteo Air Quality (CAMS), long-term climatology from NASA POWER, names from OpenStreetMap, and boundaries from geoBoundaries and the Journal officiel."],
        ["How accurate is it?", "It is a pre-feasibility screening tool. Use it to compare and shortlist sites, then confirm with field surveys before investing."],
        ["Why 69 wilayas?", "Law 26-06 of 4 April 2026 created 11 new wilayas (codes 59 to 69). MAWRED uses this division everywhere."],
        ["Can I share an analysis?", "Yes. The map's address (with lat, lon and lang, and b_lat, b_lon in compare mode) reopens the same analysis. Use the “Copy link” button."],
        ["Which languages are available?", "English, French and Arabic, with full right-to-left layout in Arabic, including the PDF report."],
        ["What happens without internet?", "MAWRED shows a short “No internet connection” message and comes back by itself when the connection returns. It never shows stored or invented values. If only the MAWRED server is down, the browser computes the scores itself from live data."],
      ],
    },
    notFound: {
      title: "Page not found",
      text: "This page does not exist or has moved.",
      home: "Back to home",
      map: "Launch the map",
    },
  },

  fr: {
    nav: {
      home: "Accueil",
      about: "À propos",
      data: "Données & sources",
      useCases: "Cas d'usage",
      faq: "FAQ",
      launch: "Ouvrir la carte",
      menu: "Ouvrir le menu",
      close: "Fermer le menu",
      skip: "Aller au contenu",
    },
    footer: {
      tagline: "MAWRED (مورد, « ressource ») : une plateforme Geo-IA d'aide à la décision pour les 69 wilayas d'Algérie.",
      sourcesTitle: "Sources de données",
      sources: "Open-Meteo · NASA POWER · OpenStreetMap Nominatim · Esri · geoBoundaries · Journal officiel (Loi 26-06)",
      disclaimer:
        "Outil de pré-faisabilité. Les scores et estimations sont des indicateurs de présélection, pas des études bancables : à confirmer par des études de terrain avant tout investissement.",
    },
    meta: {
      home: ["MAWRED · Plateforme Geo-IA d'aide à la décision pour l'Algérie", "Évaluez n'importe quel site des 69 wilayas (solaire, éolien, eau), obtenez un projet vert recommandé et une estimation budgétaire, en français, anglais et arabe."],
      about: ["À propos de MAWRED", "Pourquoi MAWRED : un seul écran pour décider où orienter les ressources de l'Algérie, en lien avec les programmes nationaux."],
      data: ["Données & sources · MAWRED", "D'où viennent les données de MAWRED, leur fréquence de mise à jour et leurs limites."],
      useCases: ["Cas d'usage · MAWRED", "Trois analyses types : solaire saharien à Adrar, eau et solaire dans les oasis de Ghardaïa, agrivoltaïsme à Biskra."],
      faq: ["FAQ · MAWRED", "Réponses aux questions fréquentes sur MAWRED."],
      notFound: ["Page introuvable · MAWRED", "Cette page n'existe pas."],
    },
    home: {
      eyebrow: "Plateforme Geo-IA d'aide à la décision · Algérie",
      title: "Sachez ce que chaque lieu d'Algérie peut offrir.",
      tagline:
        "Choisissez n'importe quel point des 69 wilayas. MAWRED lit les données climatiques en direct, évalue le solaire, l'éolien et l'eau, recommande le meilleur projet vert et estime ce que votre budget permettrait.",
      launch: "Ouvrir la carte",
      secondary: "Comment ça marche",
      howTitle: "Comment ça marche",
      steps: [
        { title: "Choisissez un lieu", text: "Cliquez sur la carte, cherchez une wilaya, une commune ou des coordonnées, ou ouvrez un site de démonstration." },
        { title: "Lecture des données en direct", text: "Conditions actuelles, 2 derniers jours et prévision sur 3 jours, poussière saharienne et climat de long terme pour ce point précis." },
        { title: "Les ressources sont évaluées", text: "Le solaire, l'éolien et l'eau sont notés de 0 à 100 à partir de ces données en direct, avec des formules publiées." },
        { title: "L'IA propose un projet", text: "Une IA conçoit le projet le mieux adapté à ces ressources et simule votre budget ; son assistant entoure sur la carte les autres lieux où il serait possible." },
      ],
      demoTitle: "Essayez un site de démonstration",
      demoText: "Chaque carte ouvre la carte interactive déjà réglée sur ce site. Les résultats sont calculés en direct ; rien n'est pré-écrit.",
      openSite: "Ouvrir l'analyse en direct",
    },
    about: {
      title: "À propos de MAWRED",
      intro:
        "MAWRED (مورد) signifie « ressource ». La plateforme examine les ressources d'un lieu (soleil, vent, eau, sol et terre) et les traduit en une recommandation claire et explicable.",
      problemTitle: "Le problème",
      problem: [
        "Les décisions sur les énergies renouvelables, l'eau et le foncier reposent souvent sur des sources dispersées : tables climatiques, cartes ministérielles, rapports d'experts et règles empiriques.",
        "Comparer deux sites, ou vérifier ce qu'un budget permettrait réellement, demande du temps et une expertise spécialisée.",
      ],
      visionTitle: "Notre vision",
      vision: [
        "Un seul écran qui répond à une question pour n'importe quel lieu d'Algérie : quel est le meilleur projet durable à réaliser ici, pourquoi, et que rapporterait-il ?",
        "Chaque chiffre est traçable : les scores et les chiffres du budget viennent de formules fixes alimentées par des données en direct. L'IA conçoit le projet et rédige le plan à partir de ces faits, sans jamais modifier un score ou un chiffre.",
      ],
      programmesTitle: "En lien avec les programmes nationaux",
      programmes: [
        { title: "Programme des 15 000 MW renouvelables", text: "Les recommandations indiquent le raccordement Sonelgaz le plus proche et dimensionnent la capacité solaire et éolienne en MW." },
        { title: "Barrage Vert", text: "Les sites de la ceinture de reboisement steppique sont signalés, avec une restauration par pompage solaire là où l'eau manque." },
        { title: "Sécurité hydrique (ANRH)", text: "Chaque plan précise le système aquifère et le niveau de stress hydrique, avec des alertes sur l'eau fossile au Sahara." },
      ],
    },
    data: {
      title: "Données & sources",
      intro: "Ce que MAWRED lit, la fraîcheur des données, et ce qu'elles ne peuvent pas dire.",
      head: ["Source", "Utilisation", "Mise à jour"],
      sources: [
        ["Open-Meteo", "Conditions actuelles, 2 derniers jours et prévision sur 3 jours : température, rayonnement, vent à 100 m, humidité, précipitations, humidité du sol, évapotranspiration", "Conditions actuelles toutes les 15 minutes ; lues à chaque analyse et relues toutes les 10 minutes quand la carte est ouverte"],
        ["Open-Meteo Qualité de l'air (CAMS)", "Poussière saharienne : épaisseur optique des aérosols, qui réduit la production solaire", "Horaire ; lue en direct"],
        ["Assistant de planification IA", "Conçoit le projet proposé, rédige le plan et répond aux questions à partir des faits en direct", "À chaque nouvelle analyse (résultats réutilisés 6 heures, usage plafonné chaque jour)"],
        ["NASA POWER", "Climatologie solaire et éolienne de long terme (backend)", "Moyennes pluriannuelles ; stables"],
        ["OpenStreetMap Nominatim", "Noms des lieux et des wilayas ; l'option « chercher d'autres lieux »", "Recherche en direct ; données cartographiques collaboratives"],
        ["Esri World Hillshade / Light Gray Canvas", "Fonds de carte", "Maintenus par le fournisseur"],
        ["geoBoundaries ADM3 (OpenStreetMap 2021)", "Limites communales, regroupées en 69 wilayas", "Instantané fixe (2021)"],
        ["Journal officiel n°25 du 5 avril 2026 (loi 26-06)", "Liste officielle des communes par wilaya", "Fixe (découpage 2026)"],
        ["Références publiques (Wikipédia, OSS, BGS, presse)", "Couches cartographiques : barrages, usines de dessalement, aquifère, transfert d'eau", "Saisies à la main ; statiques"],
      ],
      limitsTitle: "Limites, en toute transparence",
      limits: [
        "Les scores proviennent d'une fenêtre de 5 jours et des conditions actuelles (et d'une climatologie de long terme côté backend) : ce sont des indicateurs de présélection, pas des évaluations bancables de la ressource.",
        "Les couches cartographiques sont des positions de référence statiques. Seuls les barrages sont vérifiés au point près ; le contour de l'aquifère, le tracé du transfert et les usines de dessalement sont approximatifs. La couche « Plug-in ministère » (L3) ne contient qu'une ligne électrique illustrative et deux points d'exemple tant que de vraies données ministérielles ne sont pas chargées.",
        "Le projet proposé et les réponses de l'assistant sont rédigés par une IA à partir des faits en direct et peuvent contenir des erreurs ; les scores et les chiffres du budget sont toujours calculés par des formules.",
        "Le simulateur de budget utilise des coûts moyens, des facteurs de charge et des tarifs fixes ; les coûts réels dépendent du site, de la technologie et du fournisseur.",
        "Quand l'assistant montre d'autres lieux pour un projet, il compare les 69 chefs-lieux de wilaya à partir des données en direct ; chaque cercle (environ 40 km) indique une zone à étudier, pas un site précis.",
        "Les limites des wilayas proviennent des données communales OpenStreetMap 2021 regroupées selon la loi de 2026 ; de petits écarts avec les plans cadastraux officiels sont possibles. Une commune (Menaa, Batna) manque dans la source et a été intégrée à Batna.",
        "MAWRED n'affiche jamais de valeurs stockées ou inventées : sans Internet il affiche un court message hors ligne, et si la source en direct est indisponible il vous invite à réessayer.",
      ],
    },
    useCases: {
      title: "Cas d'usage",
      intro: "Trois questions types auxquelles MAWRED répond. Chaque bouton ouvre l'analyse en direct : les résultats sont calculés à ce moment-là, pas pré-écrits.",
      open: "Ouvrir l'analyse en direct",
      cases: [
        { id: "adrar", title: "Solaire saharien à Adrar", place: "Adrar (01) · Grand Sahara", text: "Ce site désertique convient-il à une centrale solaire, et que permettrait d'installer un budget donné ? Consultez le score solaire, la capacité en MW et le gaz économisé." },
        { id: "ghardaia", title: "Eau et solaire pour les oasis de Ghardaïa", place: "Ghardaïa (47) · Vallée du M'zab", text: "Comment une oasis désertique où l'eau est rare peut-elle tirer le meilleur de son soleil ? Consultez les scores solaire et hydrique et le projet que l'IA conçoit pour la vallée du M'zab." },
        { id: "biskra", title: "Agrivoltaïsme à Biskra", place: "Biskra (07) · Oasis des Ziban", text: "Panneaux et cultures peuvent-ils partager le même terrain ici ? Consultez les scores solaire et hydrique et le plan agrivoltaïque." },
      ],
    },
    faq: {
      title: "Questions fréquentes",
      items: [
        ["Qu'est-ce que MAWRED ?", "Une plateforme Geo-IA d'aide à la décision qui évalue n'importe quel lieu d'Algérie (solaire, éolien, eau), recommande un projet vert et estime ce qu'un budget permettrait."],
        ["Que peut faire l'assistant du projet ?", "Il répond à vos questions sur le projet proposé et le lieu analysé, dans les domaines de MAWRED (énergies renouvelables, eau, territoire et sites de la carte). Si vous demandez où ailleurs le projet pourrait se faire, il entoure sur la carte les lieux les plus adaptés. La conversation n'est conservée que tant que l'onglet est ouvert."],
        ["D'où viennent les données ?", "Météo et prévisions en direct d'Open-Meteo, poussières sahariennes d'Open-Meteo Air Quality (CAMS), climatologie NASA POWER, noms OpenStreetMap, limites geoBoundaries et Journal officiel."],
        ["Quelle est la précision ?", "C'est un outil de présélection (pré-faisabilité). Utilisez-le pour comparer et retenir des sites, puis confirmez par des études de terrain avant d'investir."],
        ["Pourquoi 69 wilayas ?", "La loi 26-06 du 4 avril 2026 a créé 11 nouvelles wilayas (codes 59 à 69). MAWRED utilise ce découpage partout."],
        ["Puis-je partager une analyse ?", "Oui. L'adresse de la carte (avec lat, lon et lang, et b_lat, b_lon en mode comparaison) rouvre la même analyse. Utilisez le bouton « Copier le lien »."],
        ["Quelles langues sont disponibles ?", "Français, anglais et arabe, avec une mise en page de droite à gauche complète en arabe, y compris le rapport PDF."],
        ["Que se passe-t-il sans Internet ?", "MAWRED affiche un court message « Pas de connexion Internet » et revient tout seul quand la connexion revient. Il n'affiche jamais de valeurs stockées ou inventées. Si seul le serveur MAWRED est indisponible, le navigateur calcule lui-même les scores à partir des données en direct."],
      ],
    },
    notFound: {
      title: "Page introuvable",
      text: "Cette page n'existe pas ou a été déplacée.",
      home: "Retour à l'accueil",
      map: "Ouvrir la carte",
    },
  },

  ar: {
    nav: {
      home: "الرئيسية",
      about: "من نحن",
      data: "البيانات والمصادر",
      useCases: "حالات الاستخدام",
      faq: "الأسئلة الشائعة",
      launch: "افتح الخريطة",
      menu: "فتح القائمة",
      close: "إغلاق القائمة",
      skip: "انتقل إلى المحتوى",
    },
    footer: {
      tagline: "مورد (MAWRED): منصة قرار بالذكاء الاصطناعي الجغرافي لولايات الجزائر الـ 69.",
      sourcesTitle: "مصادر البيانات",
      sources: "Open-Meteo · NASA POWER · OpenStreetMap Nominatim · Esri · geoBoundaries · الجريدة الرسمية (القانون 26-06)",
      disclaimer:
        "أداة دراسة ما قبل الجدوى. الدرجات والتقديرات مؤشرات للفرز الأولي وليست دراسات قابلة للتمويل: يجب التأكد منها بدراسات ميدانية قبل أي استثمار.",
    },
    meta: {
      home: ["مورد · منصة قرار بالذكاء الاصطناعي الجغرافي للجزائر", "قيّم أي موقع في ولايات الجزائر الـ 69 من حيث الطاقة الشمسية والرياح والمياه، واحصل على مشروع أخضر مقترح وتقدير للميزانية، بالعربية والفرنسية والإنجليزية."],
      about: ["عن مورد", "لماذا مورد: شاشة واحدة لتحديد أين توجَّه موارد الجزائر، بالارتباط بالبرامج الوطنية."],
      data: ["البيانات والمصادر · مورد", "من أين تأتي بيانات مورد، وكم مرة تُحدَّث، وما حدودها."],
      useCases: ["حالات الاستخدام · مورد", "ثلاثة تحاليل نموذجية: الطاقة الشمسية في أدرار، المياه والطاقة الشمسية في واحات غرداية، الزراعة الكهروضوئية في بسكرة."],
      faq: ["الأسئلة الشائعة · مورد", "إجابات عن الأسئلة الشائعة حول مورد."],
      notFound: ["الصفحة غير موجودة · مورد", "هذه الصفحة غير موجودة."],
    },
    home: {
      eyebrow: "منصة قرار بالذكاء الاصطناعي الجغرافي · الجزائر",
      title: "اعرف ما يمكن أن يقدّمه كل مكان في الجزائر.",
      tagline:
        "اختر أي نقطة في الولايات الـ 69. تقرأ مورد بيانات المناخ المباشرة، وتقيّم الطاقة الشمسية والرياح والمياه، وتقترح أفضل مشروع أخضر، وتقدّر ما يمكن أن تحققه ميزانيتك.",
      launch: "افتح الخريطة",
      secondary: "كيف تعمل",
      howTitle: "كيف تعمل",
      steps: [
        { title: "اختر مكانًا", text: "انقر على الخريطة، أو ابحث عن ولاية أو بلدية أو إحداثيات، أو افتح موقعًا تجريبيًا." },
        { title: "قراءة البيانات المباشرة", text: "الظروف الحالية وآخر يومين وتوقعات 3 أيام، والغبار الصحراوي والمناخ طويل المدى لتلك النقطة بالضبط." },
        { title: "تقييم الموارد", text: "تُقيَّم الطاقة الشمسية والرياح والمياه من 0 إلى 100 انطلاقًا من هذه البيانات المباشرة، بمعادلات منشورة." },
        { title: "الذكاء الاصطناعي يقترح مشروعًا", text: "يصمّم الذكاء الاصطناعي المشروع الأنسب لهذه الموارد ويحاكي ميزانيتك، ويحدد مساعده بدوائر على الخريطة الأماكن الأخرى الممكنة." },
      ],
      demoTitle: "جرّب موقعًا تجريبيًا",
      demoText: "كل بطاقة تفتح الخريطة على ذلك الموقع مباشرة. النتائج تُحسب لحظيًا؛ لا شيء مكتوب مسبقًا.",
      openSite: "افتح التحليل المباشر",
    },
    about: {
      title: "عن مورد",
      intro:
        "مورد (MAWRED) تعني “المورد”. تنظر المنصة في موارد المكان (الشمس والرياح والمياه والتربة والأرض) وتحوّلها إلى توصية واضحة وقابلة للتفسير.",
      problemTitle: "المشكلة",
      problem: [
        "غالبًا ما تُتخذ قرارات الطاقات المتجددة والمياه والأراضي اعتمادًا على مصادر متفرقة: جداول مناخية وخرائط وزارية وتقارير خبراء وقواعد تقريبية.",
        "مقارنة موقعين، أو التحقق مما ستحققه ميزانية فعلًا، يتطلب وقتًا وخبرة متخصصة.",
      ],
      visionTitle: "رؤيتنا",
      vision: [
        "شاشة واحدة تجيب عن سؤال واحد لأي مكان في الجزائر: ما أفضل مشروع مستدام يمكن إنجازه هنا، ولماذا، وماذا سيحقق؟",
        "كل رقم قابل للتتبع: الدرجات وأرقام الميزانية تأتي من معادلات ثابتة تغذيها بيانات مباشرة. ويصمّم الذكاء الاصطناعي المشروع ويكتب الخطة انطلاقًا من هذه المعطيات، دون أن يغيّر أي درجة أو رقم.",
      ],
      programmesTitle: "بالارتباط مع البرامج الوطنية",
      programmes: [
        { title: "برنامج 15000 ميغاواط من الطاقات المتجددة", text: "تشير التوصيات إلى أقرب نقطة ربط بشبكة سونلغاز وتحدد قدرة الطاقة الشمسية والريحية بالميغاواط." },
        { title: "السد الأخضر", text: "يُشار إلى المواقع الواقعة في حزام التشجير السهبي، ويُقترح الإصلاح بالضخ الشمسي حيث تندر المياه." },
        { title: "الأمن المائي (الوكالة الوطنية للموارد المائية)", text: "تحدد كل خطة النظام المائي الجوفي ومستوى الإجهاد المائي، مع تنبيهات حول المياه الأحفورية في الصحراء." },
      ],
    },
    data: {
      title: "البيانات والمصادر",
      intro: "ما يقرؤه مورد، ومدى حداثته، وما لا يمكنه إخبارك به.",
      head: ["المصدر", "الاستخدام", "التحديث"],
      sources: [
        ["Open-Meteo", "الظروف الحالية وآخر يومين وتوقعات 3 أيام: الحرارة، الإشعاع، الرياح على 100 م، الرطوبة، التساقط، رطوبة التربة، التبخر-النتح", "الظروف الحالية كل 15 دقيقة؛ تُقرأ عند كل تحليل وتُعاد قراءتها كل 10 دقائق ما دامت الخريطة مفتوحة"],
        ["Open-Meteo جودة الهواء (CAMS)", "الغبار الصحراوي: العمق البصري للهباء الجوي الذي يخفض الإنتاج الشمسي", "كل ساعة؛ قراءة مباشرة"],
        ["مساعد التخطيط بالذكاء الاصطناعي", "يصمّم المشروع المقترح ويكتب الخطة ويجيب عن الأسئلة انطلاقًا من المعطيات المباشرة", "عند كل تحليل جديد (تُعاد النتائج 6 ساعات، مع حد يومي للاستخدام)"],
        ["NASA POWER", "مناخ الشمس والرياح طويل المدى (الخادم)", "متوسطات متعددة السنوات؛ ثابتة"],
        ["OpenStreetMap Nominatim", "أسماء الأماكن والولايات؛ خيار “البحث عن أماكن أخرى”", "بحث مباشر؛ بيانات خرائط تشاركية"],
        ["Esri World Hillshade / Light Gray Canvas", "خلفيات الخريطة", "يحدّثها المزوّد"],
        ["geoBoundaries ADM3 (OpenStreetMap 2021)", "حدود البلديات، مجمّعة في 69 ولاية", "لقطة ثابتة (2021)"],
        ["الجريدة الرسمية رقم 25 الصادرة في 5 أفريل 2026 (القانون 26-06)", "القائمة الرسمية للبلديات حسب الولاية", "ثابتة (تقسيم 2026)"],
        ["مراجع عامة (ويكيبيديا، OSS، BGS، الصحافة)", "طبقات الخريطة: السدود، محطات التحلية، الخزان الجوفي، تحويل المياه", "مُدخلة يدويًا؛ ثابتة"],
      ],
      limitsTitle: "حدود بكل شفافية",
      limits: [
        "تأتي الدرجات من نافذة 5 أيام ومن الظروف الحالية (ومن مناخ طويل المدى في الخادم): إنها مؤشرات فرز أولي، وليست تقييمات للمورد قابلة للتمويل.",
        "طبقات الخريطة مواقع مرجعية ثابتة. السدود وحدها مُتحقَّق منها بدقة؛ أما حدود الخزان الجوفي ومسار التحويل ومحطات التحلية فتقريبية. وطبقة “إضافة الوزارات” (L3) لا تحتوي إلا على خط كهرباء توضيحي ونقطتين للمثال إلى أن تُحمَّل بيانات وزارية حقيقية.",
        "المشروع المقترح وإجابات المساعد يكتبها ذكاء اصطناعي انطلاقًا من المعطيات المباشرة وقد تتضمن أخطاء؛ أما الدرجات وأرقام الميزانية فتُحسب دائمًا بمعادلات.",
        "يستخدم محاكي الميزانية تكاليف متوسطة ومعاملات إنتاج وتعريفات ثابتة؛ والتكاليف الحقيقية تتوقف على الموقع والتقنية والمورِّد.",
        "عندما يعرض المساعد أماكن أخرى لمشروع ما، فإنه يقارن بين مقرات الولايات الـ69 انطلاقًا من بيانات مباشرة؛ وكل دائرة (نحو 40 كم) تشير إلى منطقة للدراسة وليس إلى موقع دقيق.",
        "حدود الولايات مأخوذة من بيانات بلديات OpenStreetMap لعام 2021 ومجمّعة وفق قانون 2026؛ قد توجد فروق طفيفة مع الخرائط المساحية الرسمية. بلدية واحدة (منعة، باتنة) غائبة عن المصدر وأُدمجت ضمن باتنة.",
        "لا تعرض مورد أبدًا قيمًا مخزّنة أو مختلقة: دون إنترنت تعرض رسالة قصيرة، وإذا تعطّل المصدر المباشر تطلب منك إعادة المحاولة.",
      ],
    },
    useCases: {
      title: "حالات الاستخدام",
      intro: "ثلاثة أسئلة نموذجية تجيب عنها مورد. كل زر يفتح التحليل المباشر: النتائج تُحسب في تلك اللحظة، وليست مكتوبة مسبقًا.",
      open: "افتح التحليل المباشر",
      cases: [
        { id: "adrar", title: "الطاقة الشمسية الصحراوية في أدرار", place: "أدرار (01) · الصحراء الكبرى", text: "هل يناسب هذا الموقع الصحراوي محطة شمسية كبرى، وماذا يمكن تركيبه بميزانية معينة؟ اطّلع على الدرجة الشمسية والقدرة بالميغاواط والغاز الموفَّر." },
        { id: "ghardaia", title: "المياه والطاقة الشمسية لواحات غرداية", place: "غرداية (47) · وادي ميزاب", text: "كيف يمكن لواحة صحراوية شحيحة المياه أن تستفيد أقصى استفادة من شمسها؟ اطّلع على درجتي الشمس والمياه والمشروع الذي يصمّمه الذكاء الاصطناعي لوادي ميزاب." },
        { id: "biskra", title: "الزراعة الكهروضوئية في بسكرة", place: "بسكرة (07) · واحات الزيبان", text: "هل يمكن للألواح والمحاصيل أن تتقاسم الأرض نفسها هنا؟ اطّلع على درجتي الشمس والمياه والخطة الكهروضوئية الزراعية." },
      ],
    },
    faq: {
      title: "الأسئلة الشائعة",
      items: [
        ["ما هي مورد؟", "منصة لدعم القرار بالذكاء الاصطناعي الجغرافي، تقيّم أي مكان في الجزائر من حيث الطاقة الشمسية والرياح والمياه، وتقترح مشروعًا أخضر، وتقدّر ما يمكن أن تحققه ميزانية ما."],
        ["ماذا يستطيع مساعد المشروع أن يفعل؟", "يجيب عن أسئلتك حول المشروع المقترح والمكان المحلَّل، ضمن مجالات مورد (الطاقات المتجددة والمياه والأراضي ومواقع الخريطة). وإذا سألته أين يمكن إنجاز المشروع أيضًا، يحيط على الخريطة بالأماكن الأنسب. وتُحفظ المحادثة فقط ما دامت علامة التبويب مفتوحة."],
        ["من أين تأتي البيانات؟", "طقس وتوقعات مباشرة من Open-Meteo، والغبار الصحراوي من Open-Meteo Air Quality (CAMS)، ومناخ طويل المدى من NASA POWER، وأسماء من OpenStreetMap، وحدود من geoBoundaries والجريدة الرسمية."],
        ["ما مدى دقتها؟", "إنها أداة فرز أولي (ما قبل الجدوى). استخدمها لمقارنة المواقع وانتقائها، ثم تأكد بدراسات ميدانية قبل الاستثمار."],
        ["لماذا 69 ولاية؟", "أنشأ القانون 26-06 المؤرخ في 4 أفريل 2026 إحدى عشرة ولاية جديدة (الرموز من 59 إلى 69). تعتمد مورد هذا التقسيم في كل مكان."],
        ["هل يمكنني مشاركة تحليل؟", "نعم. عنوان الخريطة (مع lat وlon وlang، وb_lat وb_lon في وضع المقارنة) يعيد فتح التحليل نفسه. استخدم زر “نسخ الرابط”."],
        ["ما اللغات المتاحة؟", "العربية والفرنسية والإنجليزية، مع اتجاه كامل من اليمين إلى اليسار بالعربية، بما في ذلك تقرير PDF."],
        ["ماذا يحدث دون إنترنت؟", "تعرض مورد رسالة قصيرة “لا يوجد اتصال بالإنترنت” وتعود تلقائيًا عند عودة الاتصال. ولا تعرض أبدًا قيمًا مخزّنة أو مختلقة. وإذا تعطّل خادم مورد وحده، يحسب المتصفح الدرجات بنفسه من بيانات مباشرة."],
      ],
    },
    notFound: {
      title: "الصفحة غير موجودة",
      text: "هذه الصفحة غير موجودة أو نُقلت.",
      home: "العودة إلى الرئيسية",
      map: "افتح الخريطة",
    },
  },
};
