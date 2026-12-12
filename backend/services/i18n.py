"""Trilingual (EN / FR / AR) text catalogue for the Geo-AI action-plan generator.

Templates use ``str.format`` placeholders filled by :mod:`services.scoring`.
Arabic strings are Modern Standard Arabic using official Algerian institutional names.
"""

from __future__ import annotations

from typing import Any

LANGS = ("en", "fr", "ar")

# ---------------------------------------------------------------------------
# Recommended technology labels (short, used in `simulation.recommendedTech`)
# ---------------------------------------------------------------------------
TECH_LABELS: dict[str, dict[str, str]] = {
    "SOLAR_FARM": {"en": "Utility-scale solar PV (single-axis trackers)", "fr": "Centrale PV au sol (trackers mono-axe)", "ar": "محطة طاقة شمسية كهروضوئية كبرى (متتبعات أحادية المحور)"},
    "AGRIVOLTAICS": {"en": "Agrivoltaics (elevated PV + drip-irrigated crops)", "fr": "Agrivoltaïsme (PV surélevé + cultures en goutte-à-goutte)", "ar": "الزراعة الكهروضوئية (ألواح مرتفعة + ري بالتقطير)"},
    "WIND_FARM": {"en": "Onshore wind farm (4 MW class turbines)", "fr": "Parc éolien terrestre (turbines classe 4 MW)", "ar": "مزرعة رياح برية (توربينات من فئة 4 ميغاواط)"},
    "URBAN_ROOFTOP": {"en": "Urban solar: rooftops and car-park canopies", "fr": "Solaire urbain : toitures et ombrières de parkings", "ar": "الطاقة الشمسية الحضرية: الأسطح ومظلات مواقف السيارات"},
    "GREEN_DAM": {"en": "Barrage Vert restoration with solar pumping", "fr": "Restauration du Barrage Vert avec pompage solaire", "ar": "إعادة تأهيل السد الأخضر بالضخ الشمسي"},
    "SOLAR_DESALINATION": {"en": "Solar-powered seawater desalination (SWRO)", "fr": "Dessalement d'eau de mer alimenté au solaire (OI)", "ar": "تحلية مياه البحر بالطاقة الشمسية (تناضح عكسي)"},
}

# ---------------------------------------------------------------------------
# Step timelines (4 steps, last one is calibrated to the target year)
# ---------------------------------------------------------------------------
TIMELINES: dict[str, list[str]] = {
    "en": ["Months 0–6 ({y0})", "Months 6–18", "Months 18–36", "Scale-up to {year}"],
    "fr": ["Mois 0–6 ({y0})", "Mois 6–18", "Mois 18–36", "Passage à l'échelle d'ici {year}"],
    "ar": ["الأشهر 0–6 ({y0})", "الأشهر 6–18", "الأشهر 18–36", "التوسيع في أفق {year}"],
}

PRIORITY_LEVELS: dict[str, dict[str, str]] = {
    "critical": {"en": "CRITICAL", "fr": "CRITIQUE", "ar": "حرجة"},
    "high": {"en": "HIGH PRIORITY", "fr": "PRIORITÉ HAUTE", "ar": "أولوية عالية"},
    "strategic": {"en": "STRATEGIC", "fr": "STRATÉGIQUE", "ar": "استراتيجية"},
}

# ---------------------------------------------------------------------------
# Action-plan templates per recommended project type
# Placeholders: {place} {wilaya} {radiation} {wind} {solar} {windScore} {water}
#               {capacity} {gas} {year} {homes}
# ---------------------------------------------------------------------------
PLANS: dict[str, dict[str, dict[str, Any]]] = {
    "SOLAR_FARM": {
        "en": {
            "title": "Utility-scale solar PV plant for {wilaya}",
            "summary": "{place} receives {radiation} MJ/m² of solar energy per day (solar score {solar}/100). A {capacity} MW single-axis tracking PV plant would feed Algeria's 15,000 MW renewable programme and free about {gas} m³ of natural gas every year for export.",
            "agency": "Sonelgaz / SKTM, with CEREFE oversight",
            "theme": "15 GW national solar programme",
            "steps": [
                ("Resource & land qualification", "Run a 12-month ground irradiance campaign (pyranometers + soiling station) and secure state land through the wilaya Domains directorate."),
                ("Tender & financing", "Launch a Sonelgaz/SKTM EPC tender for bifacial single-axis tracking PV with robotic dry cleaning against sand; target 70% local content."),
                ("Construction & grid connection", "Build in phased 20 MW blocks and connect to the nearest Sonelgaz HV substation; train local technicians from the wilaya's vocational centres."),
                ("Scale-up & storage", "Add battery storage for the evening peak and extend capacity to meet the {year} target under CEREFE monitoring."),
            ],
        },
        "fr": {
            "title": "Centrale solaire photovoltaïque à grande échelle pour {wilaya}",
            "summary": "{place} reçoit {radiation} MJ/m² d'énergie solaire par jour (score solaire {solar}/100). Une centrale PV de {capacity} MW à trackers mono-axe alimenterait le programme national de 15 000 MW et libérerait environ {gas} m³ de gaz naturel par an pour l'exportation.",
            "agency": "Sonelgaz / SKTM, sous la supervision du CEREFE",
            "theme": "Programme solaire national de 15 GW",
            "steps": [
                ("Qualification du gisement et du foncier", "Mener une campagne de mesure d'irradiation de 12 mois (pyranomètres + station d'encrassement) et sécuriser le foncier auprès de la direction des Domaines de la wilaya."),
                ("Appel d'offres et financement", "Lancer un appel d'offres EPC Sonelgaz/SKTM pour du PV bifacial sur trackers avec nettoyage robotisé à sec contre le sable ; viser 70 % d'intégration locale."),
                ("Construction et raccordement", "Construire par tranches de 20 MW et raccorder au poste HT Sonelgaz le plus proche ; former des techniciens locaux dans les centres de formation professionnelle de la wilaya."),
                ("Extension et stockage", "Ajouter du stockage par batteries pour la pointe du soir et étendre la capacité pour atteindre l'objectif {year} sous le suivi du CEREFE."),
            ],
        },
        "ar": {
            "title": "محطة طاقة شمسية كهروضوئية كبرى لولاية {wilaya}",
            "summary": "تتلقى منطقة {place} ما يعادل {radiation} ميغاجول/م² من الطاقة الشمسية يوميًا (مؤشر شمسي {solar}/100). ومن شأن محطة كهروضوئية بقدرة {capacity} ميغاواط مزودة بمتتبعات أحادية المحور أن تدعم البرنامج الوطني للطاقات المتجددة (15000 ميغاواط) وأن توفر نحو {gas} م³ من الغاز الطبيعي سنويًا لفائدة التصدير.",
            "agency": "سونلغاز / شركة كهرباء وطاقات متجددة (SKTM) بإشراف محافظة الطاقات المتجددة والفعالية الطاقوية (CEREFE)",
            "theme": "البرنامج الوطني للطاقة الشمسية 15 جيغاواط",
            "steps": [
                ("تأهيل المورد الشمسي والعقار", "إجراء حملة قياس للإشعاع الشمسي لمدة 12 شهرًا (أجهزة قياس الإشعاع ومحطة لرصد الاتساخ) وتأمين العقار لدى مديرية أملاك الدولة للولاية."),
                ("المناقصة والتمويل", "إطلاق مناقصة إنجاز (EPC) من طرف سونلغاز/SKTM لألواح ثنائية الوجه على متتبعات مع تنظيف آلي جاف ضد الرمال، مع استهداف نسبة إدماج محلي تبلغ 70%."),
                ("الإنجاز والربط بالشبكة", "الإنجاز على مراحل بوحدات قدرتها 20 ميغاواط والربط بأقرب محطة تحويل للتوتر العالي تابعة لسونلغاز، مع تكوين تقنيين محليين في مراكز التكوين المهني بالولاية."),
                ("التوسيع والتخزين", "إضافة بطاريات تخزين لتغطية ذروة الاستهلاك المسائية وتوسيع القدرة لبلوغ هدف {year} تحت متابعة محافظة الطاقات المتجددة."),
            ],
        },
    },
    "AGRIVOLTAICS": {
        "en": {
            "title": "Agrivoltaic oasis farm for {wilaya}",
            "summary": "{place} combines strong sunshine ({radiation} MJ/m²/day) with active oasis agriculture. Elevated PV over date palms and vegetables cuts evaporation by up to 30%, protects crops from heat stress and powers solar drip-irrigation pumps — food security and clean energy on the same hectare.",
            "agency": "Ministry of Agriculture & ODAS, with CEREFE and ANRH",
            "theme": "Food security + clean energy",
            "steps": [
                ("Pilot plots & groundwater audit", "Select pilot plots with local farmer cooperatives and map aquifer levels and salinity with ANRH before any new withdrawal."),
                ("Elevated PV + drip irrigation", "Install 3–4 m elevated bifacial PV over date palms, market vegetables or fodder, with solar-pumped smart drip irrigation and soil-moisture sensors."),
                ("Cooperative clusters", "Replicate across cooperative clusters with ODAS incentives; sell surplus power to Sonelgaz and set up cold storage for dates."),
                ("Regional agrivoltaic corridor", "Scale to a regional agrivoltaic corridor by {year}, tracking water savings and crop yields with CRSTRA field stations."),
            ],
        },
        "fr": {
            "title": "Ferme agrivoltaïque oasienne pour {wilaya}",
            "summary": "{place} associe un fort ensoleillement ({radiation} MJ/m²/jour) à une agriculture oasienne active. Le PV surélevé au-dessus des palmiers dattiers et des maraîchages réduit l'évaporation jusqu'à 30 %, protège les cultures du stress thermique et alimente des pompes d'irrigation goutte-à-goutte solaires — sécurité alimentaire et énergie propre sur le même hectare.",
            "agency": "Ministère de l'Agriculture et ODAS, avec le CEREFE et l'ANRH",
            "theme": "Sécurité alimentaire + énergie propre",
            "steps": [
                ("Parcelles pilotes et audit des nappes", "Sélectionner des parcelles pilotes avec les coopératives agricoles locales et cartographier le niveau et la salinité des nappes avec l'ANRH avant tout nouveau prélèvement."),
                ("PV surélevé + goutte-à-goutte", "Installer du PV bifacial surélevé de 3 à 4 m au-dessus des palmiers, maraîchages ou fourrages, avec irrigation goutte-à-goutte intelligente à pompage solaire et capteurs d'humidité du sol."),
                ("Grappes coopératives", "Dupliquer dans des grappes coopératives avec les incitations de l'ODAS ; vendre le surplus d'électricité à Sonelgaz et créer des chambres froides pour les dattes."),
                ("Corridor agrivoltaïque régional", "Étendre à un corridor agrivoltaïque régional d'ici {year}, en suivant les économies d'eau et les rendements avec les stations du CRSTRA."),
            ],
        },
        "ar": {
            "title": "مزرعة واحاتية للزراعة الكهروضوئية في ولاية {wilaya}",
            "summary": "تجمع منطقة {place} بين إشعاع شمسي قوي ({radiation} ميغاجول/م² يوميًا) ونشاط فلاحي واحاتي حيوي. تقلل الألواح المرتفعة فوق النخيل والخضروات التبخر بنسبة تصل إلى 30% وتحمي المحاصيل من الإجهاد الحراري وتشغّل مضخات الري بالتقطير الشمسية، ما يحقق الأمن الغذائي والطاقة النظيفة على الهكتار نفسه.",
            "agency": "وزارة الفلاحة والتنمية الريفية وديوان تنمية الزراعة الصناعية بالأراضي الصحراوية (ODAS)، بالتنسيق مع CEREFE والوكالة الوطنية للموارد المائية (ANRH)",
            "theme": "الأمن الغذائي + الطاقة النظيفة",
            "steps": [
                ("قطع نموذجية وتدقيق المياه الجوفية", "اختيار قطع نموذجية بالتعاون مع التعاونيات الفلاحية المحلية، ورسم خرائط مستوى وملوحة الطبقات المائية مع الوكالة الوطنية للموارد المائية قبل أي سحب جديد."),
                ("ألواح مرتفعة وري بالتقطير", "تركيب ألواح ثنائية الوجه مرتفعة بين 3 و4 أمتار فوق النخيل أو الخضروات أو الأعلاف، مع ري ذكي بالتقطير يعمل بالضخ الشمسي وأجهزة استشعار لرطوبة التربة."),
                ("تجمعات تعاونية", "تعميم التجربة على تجمعات تعاونية بفضل تحفيزات ديوان ODAS، وبيع فائض الكهرباء لسونلغاز وإنشاء غرف تبريد لحفظ التمور."),
                ("رواق جهوي للزراعة الكهروضوئية", "التوسع نحو رواق جهوي للزراعة الكهروضوئية في أفق {year}، مع متابعة اقتصاد المياه والمردودية بمحطات مركز البحث العلمي والتقني حول المناطق الجافة (CRSTRA)."),
            ],
        },
    },
    "WIND_FARM": {
        "en": {
            "title": "Onshore wind farm for {wilaya}",
            "summary": "{place} sustains average hub-height winds of {wind} km/h at 100 m (wind score {windScore}/100), inside one of Algeria's high-wind corridors pioneered by the Kabertene wind farm (Adrar). A {capacity} MW wind farm complements solar at night and in winter, saving about {gas} m³ of gas per year.",
            "agency": "Sonelgaz, with CDER wind-atlas support and CEREFE",
            "theme": "Wind diversification of the energy mix",
            "steps": [
                ("Wind resource audit", "Erect a 100 m met mast plus LiDAR for a 12-month bankable wind campaign, cross-checked with the CDER national wind atlas."),
                ("Micro-siting & permits", "Micro-site 4 MW class turbines away from dunes, oasis palm groves and migratory bird corridors; complete the environmental impact study."),
                ("Construction & substation", "Build the turbines with sand-sealed nacelles, connect to the nearest Sonelgaz substation and pair with battery storage."),
                ("Hybrid wind-solar hub", "Hybridise with PV to flatten the daily profile and reach the {year} capacity target."),
            ],
        },
        "fr": {
            "title": "Parc éolien terrestre pour {wilaya}",
            "summary": "{place} enregistre des vents moyens de {wind} km/h à 100 m (score éolien {windScore}/100), dans l'un des corridors venteux d'Algérie inaugurés par la ferme éolienne de Kabertene (Adrar). Un parc de {capacity} MW compléterait le solaire la nuit et en hiver, économisant environ {gas} m³ de gaz par an.",
            "agency": "Sonelgaz, avec l'atlas éolien du CDER et le CEREFE",
            "theme": "Diversification éolienne du mix énergétique",
            "steps": [
                ("Audit du gisement éolien", "Installer un mât de mesure de 100 m et un LiDAR pour une campagne de vent bancable de 12 mois, recoupée avec l'atlas éolien national du CDER."),
                ("Micro-implantation et permis", "Implanter des turbines de classe 4 MW à l'écart des dunes, des palmeraies et des couloirs d'oiseaux migrateurs ; réaliser l'étude d'impact environnemental."),
                ("Construction et poste source", "Construire avec des nacelles étanches au sable, raccorder au poste Sonelgaz le plus proche et coupler à un stockage par batteries."),
                ("Pôle hybride éolien-solaire", "Hybrider avec du PV pour lisser le profil journalier et atteindre l'objectif de capacité {year}."),
            ],
        },
        "ar": {
            "title": "مزرعة رياح برية لولاية {wilaya}",
            "summary": "تسجل منطقة {place} متوسط سرعة رياح يبلغ {wind} كم/سا على ارتفاع 100 متر (مؤشر الرياح {windScore}/100)، ضمن أحد أروقة الرياح القوية في الجزائر التي دشنتها مزرعة رياح كابرتان (أدرار). ومن شأن مزرعة بقدرة {capacity} ميغاواط أن تكمل الطاقة الشمسية ليلًا وشتاءً، موفرة نحو {gas} م³ من الغاز سنويًا.",
            "agency": "سونلغاز، بدعم من أطلس الرياح لمركز تنمية الطاقات المتجددة (CDER) ومحافظة CEREFE",
            "theme": "تنويع المزيج الطاقوي بطاقة الرياح",
            "steps": [
                ("تدقيق مورد الرياح", "نصب صارية قياس بارتفاع 100 متر وجهاز LiDAR لحملة قياس رياح موثوقة مدتها 12 شهرًا، مع مقارنتها بالأطلس الوطني للرياح لمركز CDER."),
                ("تحديد المواقع الدقيقة والتراخيص", "توطين توربينات من فئة 4 ميغاواط بعيدًا عن الكثبان وبساتين النخيل وممرات الطيور المهاجرة، وإنجاز دراسة التأثير على البيئة."),
                ("الإنجاز ومحطة التحويل", "تركيب توربينات بحجرات محكمة ضد الرمال، والربط بأقرب محطة تحويل لسونلغاز مع إضافة بطاريات تخزين."),
                ("قطب هجين رياح-شمس", "التهجين مع الطاقة الكهروضوئية لتسطيح منحنى الإنتاج اليومي وبلوغ هدف القدرة لسنة {year}."),
            ],
        },
    },
    "URBAN_ROOFTOP": {
        "en": {
            "title": "Solar canopies and rooftops for {wilaya}'s public buildings",
            "summary": "{place} is a dense urban area with little free land, so the sun is harvested where people already are: on the roofs of schools, hospitals and administrations, and on shade canopies over public car parks. {capacity} MW can supply about {homes} households and relieve the summer peak on the Sonelgaz grid.",
            "agency": "APC & wilaya, Sonelgaz Distribution and APRUE",
            "theme": "Urban solar",
            "steps": [
                ("Roof and car-park survey", "Map public roofs and car parks with drone imagery and check structures and grid connection points."),
                ("Public buildings first", "Install rooftop PV with net metering on schools, hospitals and APC buildings."),
                ("Car-park shade canopies", "Build solar canopies over public car parks: shade in summer, power for public lighting and EV charging."),
                ("Neighbourhood scale-up", "Extend to AADL housing estates and covered markets through green credit with public banks by {year}."),
            ],
        },
        "fr": {
            "title": "Ombrières et toitures solaires pour les bâtiments publics de {wilaya}",
            "summary": "{place} est une zone urbaine dense avec peu de foncier libre : le soleil est donc capté là où se trouvent déjà les habitants, sur les toits des écoles, hôpitaux et administrations, et sur des ombrières au-dessus des parkings publics. {capacity} MW peuvent alimenter environ {homes} foyers et soulager la pointe estivale du réseau Sonelgaz.",
            "agency": "APC et wilaya, Sonelgaz Distribution et APRUE",
            "theme": "Solaire urbain",
            "steps": [
                ("Relevé des toitures et parkings", "Cartographier les toitures et parkings publics par drone et vérifier les structures et points de raccordement."),
                ("Bâtiments publics d'abord", "Installer du PV en toiture avec comptage net sur les écoles, hôpitaux et sièges d'APC."),
                ("Ombrières de parkings", "Construire des ombrières solaires sur les parkings publics : ombre en été, électricité pour l'éclairage public et la recharge des véhicules électriques."),
                ("Extension aux quartiers", "Étendre aux cités AADL et aux marchés couverts grâce au crédit vert des banques publiques d'ici {year}."),
            ],
        },
        "ar": {
            "title": "مظلات وأسطح شمسية للمباني العمومية في ولاية {wilaya}",
            "summary": "تُعد {place} منطقة حضرية كثيفة قليلة العقار الشاغر، لذلك تُستغل الشمس حيث يوجد الناس أصلًا: على أسطح المدارس والمستشفيات والإدارات، وعلى مظلات فوق مواقف السيارات العمومية. يمكن لـ {capacity} ميغاواط تزويد نحو {homes} أسرة وتخفيف ذروة الصيف على شبكة سونلغاز.",
            "agency": "المجلس الشعبي البلدي والولاية، سونلغاز للتوزيع والوكالة الوطنية لترقية وترشيد استعمال الطاقة (APRUE)",
            "theme": "الطاقة الشمسية الحضرية",
            "steps": [
                ("مسح الأسطح ومواقف السيارات", "مسح الأسطح ومواقف السيارات العمومية بالطائرات المسيّرة والتحقق من الهياكل ونقاط الربط بالشبكة."),
                ("المباني العمومية أولًا", "تركيب ألواح شمسية بنظام القياس الصافي على المدارس والمستشفيات ومقرات البلديات."),
                ("مظلات شمسية لمواقف السيارات", "إنجاز مظلات شمسية فوق مواقف السيارات العمومية: ظل في الصيف وكهرباء للإنارة العمومية وشحن السيارات الكهربائية."),
                ("التوسيع إلى الأحياء", "التوسيع إلى أحياء عدل والأسواق المغطاة عبر القرض الأخضر مع البنوك العمومية في أفق {year}."),
            ],
        },
    },
    "GREEN_DAM": {
        "en": {
            "title": "Barrage Vert restoration & aquifer recharge for {wilaya}",
            "summary": "{place} lies in the steppe belt of the Barrage Vert (Green Dam), Algeria's 1,500 km shield against desertification. With a water shield of {water}/100, the priority is restoring degraded rangeland with drought-tolerant trees irrigated by solar pumps, while recharging the aquifer through small water-spreading structures.",
            "agency": "Direction Générale des Forêts (DGF) – Barrage Vert programme, with ANRH",
            "theme": "Anti-desertification & aquifer recharge",
            "steps": [
                ("Degradation & sand-encroachment mapping", "Map degraded land, sand-encroachment fronts and recharge zones with DGF, ANRH and Sentinel-2 NDVI time series."),
                ("Solar-pumped planting", "Plant Aleppo pine, Atlas pistachio, acacia and saltbush in contour bands, irrigated by solar pumps with drip lines during establishment."),
                ("Aquifer recharge works", "Build gabion check dams and water-spreading structures on wadis to recharge the aquifer, monitored by ANRH piezometers."),
                ("Pastoral co-management", "Hand restored plots to local agro-pastoral cooperatives with rotational grazing plans to sustain the Green Dam by {year}."),
            ],
        },
        "fr": {
            "title": "Restauration du Barrage Vert et recharge des nappes pour {wilaya}",
            "summary": "{place} se trouve dans la ceinture steppique du Barrage Vert, le bouclier de 1 500 km de l'Algérie contre la désertification. Avec un bouclier hydrique de {water}/100, la priorité est de restaurer les parcours dégradés avec des essences résistantes à la sécheresse irriguées par pompage solaire, tout en rechargeant la nappe par de petits ouvrages d'épandage.",
            "agency": "Direction Générale des Forêts (DGF) – programme Barrage Vert, avec l'ANRH",
            "theme": "Lutte contre la désertification et recharge des nappes",
            "steps": [
                ("Cartographie de la dégradation et de l'ensablement", "Cartographier les terres dégradées, les fronts d'ensablement et les zones de recharge avec la DGF, l'ANRH et les séries NDVI de Sentinel-2."),
                ("Plantation à pompage solaire", "Planter pin d'Alep, pistachier de l'Atlas, acacia et atriplex en bandes de niveau, irrigués par pompage solaire en goutte-à-goutte pendant l'installation."),
                ("Ouvrages de recharge des nappes", "Construire des seuils en gabions et des ouvrages d'épandage sur les oueds pour recharger la nappe, suivis par les piézomètres de l'ANRH."),
                ("Cogestion pastorale", "Confier les parcelles restaurées aux coopératives agropastorales locales avec des plans de pâturage en rotation pour pérenniser le Barrage Vert d'ici {year}."),
            ],
        },
        "ar": {
            "title": "إعادة تأهيل السد الأخضر وتغذية الطبقات المائية في ولاية {wilaya}",
            "summary": "تقع منطقة {place} في الحزام السهبي للسد الأخضر، الدرع الجزائري الممتد على 1500 كم لمكافحة التصحر. ومع مؤشر حماية مائية يبلغ {water}/100، تتمثل الأولوية في إعادة تأهيل المراعي المتدهورة بأشجار مقاومة للجفاف تُسقى بالضخ الشمسي، مع تغذية الطبقة المائية عبر منشآت صغيرة لنشر المياه.",
            "agency": "المديرية العامة للغابات (DGF) – برنامج السد الأخضر، بالتنسيق مع الوكالة الوطنية للموارد المائية (ANRH)",
            "theme": "مكافحة التصحر وتغذية الطبقات المائية",
            "steps": [
                ("رسم خرائط التدهور وزحف الرمال", "رسم خرائط الأراضي المتدهورة وجبهات زحف الرمال ومناطق التغذية بالتعاون مع المديرية العامة للغابات والوكالة الوطنية للموارد المائية وسلاسل مؤشر NDVI من القمر Sentinel-2."),
                ("التشجير بالضخ الشمسي", "غرس الصنوبر الحلبي والبطم الأطلسي والأكاسيا والقطف في أشرطة كنتورية، مع سقيها بالتقطير عبر الضخ الشمسي خلال مرحلة النمو الأولى."),
                ("منشآت تغذية الطبقات المائية", "إنجاز عتبات من القفف الحجرية (الغابيون) ومنشآت لنشر المياه على الأودية لتغذية الطبقة المائية، مع متابعتها بمقاييس المستوى البيزومترية للوكالة ANRH."),
                ("التسيير الرعوي المشترك", "تسليم القطع المستصلحة للتعاونيات الفلاحية الرعوية المحلية مع مخططات رعي دوري لضمان ديمومة السد الأخضر في أفق {year}."),
            ],
        },
    },
    "SOLAR_DESALINATION": {
        "en": {
            "title": "Solar-powered desalination for {wilaya}",
            "summary": "{place} is a coastal wilaya under growing water stress (water shield {water}/100) after successive droughts. Pairing a {capacity} MW solar plant with reverse-osmosis seawater desalination secures drinking water while cutting the gas burned by existing desalination plants.",
            "agency": "Ministry of Water Resources, AEC & ADE, with Sonelgaz",
            "theme": "Coastal water security",
            "steps": [
                ("Site & marine study", "Select the intake/outfall site with AEC, run bathymetry and brine-dispersion studies to protect Posidonia seagrass."),
                ("Solar + SWRO design", "Design a modular SWRO unit with energy-recovery devices, powered by an adjacent PV plant and backed by the Sonelgaz grid at night."),
                ("Build & connect to ADE network", "Build in modules and connect to ADE storage reservoirs and the wilaya's drinking-water network."),
                ("Scale-up & reuse", "Scale capacity to the {year} demand and couple with treated wastewater reuse (ONA) for irrigation."),
            ],
        },
        "fr": {
            "title": "Dessalement alimenté au solaire pour {wilaya}",
            "summary": "{place} est une wilaya côtière soumise à un stress hydrique croissant (bouclier hydrique {water}/100) après des sécheresses successives. Coupler une centrale solaire de {capacity} MW à une station de dessalement par osmose inverse sécurise l'eau potable tout en réduisant le gaz brûlé par les stations existantes.",
            "agency": "Ministère des Ressources en Eau, AEC et ADE, avec Sonelgaz",
            "theme": "Sécurité hydrique côtière",
            "steps": [
                ("Étude de site et marine", "Choisir le site de prise et de rejet avec l'AEC, réaliser la bathymétrie et l'étude de dispersion de la saumure pour protéger les herbiers de posidonie."),
                ("Conception solaire + OI", "Concevoir une unité modulaire d'osmose inverse avec récupération d'énergie, alimentée par une centrale PV adjacente et secourue par le réseau Sonelgaz la nuit."),
                ("Construction et raccordement ADE", "Construire par modules et raccorder aux réservoirs de l'ADE et au réseau d'eau potable de la wilaya."),
                ("Extension et réutilisation", "Adapter la capacité à la demande {year} et coupler à la réutilisation des eaux usées épurées (ONA) pour l'irrigation."),
            ],
        },
        "ar": {
            "title": "تحلية مياه البحر بالطاقة الشمسية في ولاية {wilaya}",
            "summary": "تُعد {place} ولاية ساحلية تعاني إجهادًا مائيًا متزايدًا (مؤشر الحماية المائية {water}/100) بعد موجات جفاف متتالية. ويضمن ربط محطة شمسية بقدرة {capacity} ميغاواط بمحطة لتحلية مياه البحر بالتناضح العكسي تأمين مياه الشرب مع تقليص الغاز المستهلك في محطات التحلية الحالية.",
            "agency": "وزارة الري، الشركة الجزائرية للطاقة (AEC) والجزائرية للمياه (ADE)، بالتنسيق مع سونلغاز",
            "theme": "الأمن المائي الساحلي",
            "steps": [
                ("دراسة الموقع والبيئة البحرية", "اختيار موقع المأخذ والمصب مع الشركة الجزائرية للطاقة، وإنجاز دراسات قياس الأعماق وانتشار المحلول الملحي لحماية مروج البوسيدونيا."),
                ("تصميم منظومة شمسية وتحلية", "تصميم وحدة تحلية معيارية بالتناضح العكسي مزودة بأجهزة استرجاع الطاقة، تُغذّى بمحطة كهروضوئية مجاورة وبشبكة سونلغاز ليلًا."),
                ("الإنجاز والربط بشبكة ADE", "الإنجاز على شكل وحدات والربط بخزانات الجزائرية للمياه وبشبكة مياه الشرب في الولاية."),
                ("التوسيع وإعادة الاستعمال", "رفع القدرة لتلبية الطلب في أفق {year} وربطها بإعادة استعمال المياه المستعملة المعالجة (الديوان الوطني للتطهير) في السقي."),
            ],
        },
    },
}

# ---------------------------------------------------------------------------
# Local-context notes  (id, tone) -> text template
# ---------------------------------------------------------------------------
CONTEXT: dict[str, dict[str, str]] = {
    "grid_rin": {
        "en": "Interconnected national grid (RIN): {km} km to the nearest Sonelgaz HV node — fits the 15,000 MW renewable programme.",
        "fr": "Réseau interconnecté national (RIN) : {km} km du nœud HT Sonelgaz le plus proche — compatible avec le programme de 15 000 MW.",
        "ar": "الشبكة الوطنية المترابطة (RIN): {km} كم عن أقرب عقدة توتر عالٍ لسونلغاز — ملائم للبرنامج الوطني 15000 ميغاواط.",
    },
    "grid_piat": {
        "en": "Adrar–In Salah–Timimoun pole (PIAT): {km} km to the nearest Sonelgaz node; new capacity displaces local gas turbines.",
        "fr": "Pôle Adrar–In Salah–Timimoun (PIAT) : {km} km du nœud Sonelgaz le plus proche ; la nouvelle capacité remplace les turbines à gaz locales.",
        "ar": "قطب أدرار–عين صالح–تيميمون (PIAT): {km} كم عن أقرب عقدة لسونلغاز؛ القدرة الجديدة تعوّض التوربينات الغازية المحلية.",
    },
    "grid_sktm": {
        "en": "Isolated southern grid (SKTM): {km} km to the nearest node; solar + storage replaces costly diesel and gas generation.",
        "fr": "Réseau isolé du Sud (SKTM) : {km} km du nœud le plus proche ; le solaire + stockage remplace une production diesel et gaz coûteuse.",
        "ar": "الشبكة الجنوبية المعزولة (SKTM): {km} كم عن أقرب عقدة؛ الطاقة الشمسية مع التخزين تعوّض التوليد المكلف بالديزل والغاز.",
    },
    "barrage_vert": {
        "en": "Inside the Barrage Vert (Green Dam) belt: eligible for DGF national reforestation funding.",
        "fr": "Dans la ceinture du Barrage Vert : éligible au financement national de reboisement de la DGF.",
        "ar": "داخل حزام السد الأخضر: مؤهل للاستفادة من التمويل الوطني لإعادة التشجير لدى المديرية العامة للغابات.",
    },
    "water_stress": {
        "en": "ANRH water stress (shield {water}/100): favour dry panel cleaning, drip irrigation and metered withdrawals.",
        "fr": "Stress hydrique ANRH (bouclier {water}/100) : privilégier le nettoyage à sec, le goutte-à-goutte et les prélèvements comptés.",
        "ar": "إجهاد مائي حسب الوكالة الوطنية للموارد المائية (مؤشر {water}/100): يُفضَّل التنظيف الجاف للألواح والري بالتقطير وعدّ الكميات المسحوبة.",
    },
    "water_ok": {
        "en": "Water outlook acceptable (shield {water}/100). Register any withdrawal with ANRH.",
        "fr": "Situation hydrique acceptable (bouclier {water}/100). Déclarer tout prélèvement à l'ANRH.",
        "ar": "الوضع المائي مقبول (مؤشر {water}/100). يجب التصريح بأي سحب لدى الوكالة الوطنية للموارد المائية.",
    },
    "heat_derate": {
        "en": "Extreme heat ({temp} °C): PV output derated by thermal losses — specify high-temperature modules and wider row spacing.",
        "fr": "Chaleur extrême ({temp} °C) : production PV réduite par les pertes thermiques — prévoir des modules haute température et un espacement accru.",
        "ar": "حرارة شديدة ({temp} °م): انخفاض مردود الألواح بسبب الضياع الحراري — يُنصح بوحدات مقاومة للحرارة وتباعد أكبر بين الصفوف.",
    },
    "odas": {
        "en": "Eligible for ODAS Saharan agriculture incentives for new irrigated farmland.",
        "fr": "Éligible aux incitations de l'ODAS pour la mise en valeur agricole saharienne.",
        "ar": "مؤهل لتحفيزات ديوان ODAS لاستصلاح الأراضي الفلاحية الصحراوية.",
    },
    "desal": {
        "en": "Coastal site: solar desalination can relieve dams and the Mitidja/Oranie coastal aquifers threatened by seawater intrusion.",
        "fr": "Site côtier : le dessalement solaire peut soulager les barrages et les nappes côtières menacées par l'intrusion saline.",
        "ar": "موقع ساحلي: يمكن للتحلية الشمسية تخفيف الضغط على السدود والطبقات المائية الساحلية المهددة بتسرب مياه البحر.",
    },
}

# ---------------------------------------------------------------------------
# Ministry layer labels
# ---------------------------------------------------------------------------
GRID_READINESS: dict[str, dict[str, str]] = {
    "high": {"en": "High — {net} backbone within {km} km", "fr": "Élevée — réseau {net} à {km} km", "ar": "عالية — شبكة {net} على بعد {km} كم"},
    "medium": {"en": "Medium — {km} km from the {net} network, line extension or reinforcement needed", "fr": "Moyenne — à {km} km du réseau {net}, extension ou renforcement nécessaire", "ar": "متوسطة — على بعد {km} كم من شبكة {net}، يلزم تمديد الخط أو تقويته"},
    "low": {"en": "Low — off-grid / mini-grid with storage ({km} km to {net})", "fr": "Faible — hors réseau / mini-réseau avec stockage ({km} km du {net})", "ar": "ضعيفة — شبكة مصغرة مستقلة مع تخزين ({km} كم عن {net})"},
}

AQUIFERS: dict[str, dict[str, str]] = {
    "sass": {
        "en": "Northern Sahara Aquifer System (Continental Intercalaire / Complexe Terminal) — fossil, non-renewable: {level}",
        "fr": "Système Aquifère du Sahara Septentrional (Continental Intercalaire / Complexe Terminal) — fossile, non renouvelable : {level}",
        "ar": "نظام الطبقات المائية للصحراء الشمالية (المتداخل القاري / المركب النهائي) — مياه أحفورية غير متجددة: {level}",
    },
    "hoggar": {
        "en": "Hoggar–Tassili alluvial inferoflux aquifers (wadi beds) — limited, rain-dependent recharge: {level}",
        "fr": "Nappes d'inféroflux alluviales du Hoggar–Tassili (lits d'oueds) — recharge limitée et dépendante des pluies : {level}",
        "ar": "طبقات مياه تحت-مجرى الأودية في الهقار والطاسيلي — تغذية محدودة مرتبطة بالأمطار: {level}",
    },
    "steppe": {
        "en": "Steppe basins (Chott Chergui / Hodna / Zahrez) — over-pumped, recharge works needed: {level}",
        "fr": "Bassins steppiques (Chott Chergui / Hodna / Zahrez) — surexploités, ouvrages de recharge nécessaires : {level}",
        "ar": "أحواض السهوب (الشط الشرقي / الحضنة / الزهرز) — استغلال مفرط وتحتاج منشآت تغذية: {level}",
    },
    "coastal": {
        "en": "Coastal & Tell aquifers + dam reservoirs (Mitidja, Soummam, Seybouse) — seawater-intrusion watch: {level}",
        "fr": "Nappes côtières et telliennes + barrages (Mitidja, Soummam, Seybouse) — surveillance de l'intrusion saline : {level}",
        "ar": "الطبقات المائية الساحلية والتلية والسدود (متيجة، الصومام، سيبوس) — مراقبة تسرب مياه البحر: {level}",
    },
}

STRESS_LEVELS: dict[str, dict[str, str]] = {
    "critical": {"en": "critical stress", "fr": "stress critique", "ar": "إجهاد حرج"},
    "high": {"en": "high stress", "fr": "stress élevé", "ar": "إجهاد مرتفع"},
    "moderate": {"en": "moderate stress", "fr": "stress modéré", "ar": "إجهاد معتدل"},
    "low": {"en": "low stress", "fr": "stress faible", "ar": "إجهاد منخفض"},
}

BARRAGE_VERT_NOTE: dict[str, dict[str, str]] = {
    "inside": {"en": "Inside the Barrage Vert belt (DGF programme)", "fr": "Dans la ceinture du Barrage Vert (programme DGF)", "ar": "داخل حزام السد الأخضر (برنامج المديرية العامة للغابات)"},
    "edge": {"en": "On the edge of the Barrage Vert belt ({km} km)", "fr": "En bordure du Barrage Vert ({km} km)", "ar": "على حافة حزام السد الأخضر ({km} كم)"},
    "outside": {"en": "Outside the Barrage Vert belt", "fr": "Hors de la ceinture du Barrage Vert", "ar": "خارج حزام السد الأخضر"},
}

# ---------------------------------------------------------------------------
# Comparison
# ---------------------------------------------------------------------------
COMPARE: dict[str, dict[str, str]] = {
    "en": {
        "rec": "Prioritise site {winner} ({winnerName}): overall sustainability {winnerScore}/100 vs {loserScore}/100. Best use of the budget: {winnerTech} at {winnerName}; {loserName} is better suited to {loserTech}.",
        "tie": "Both sites score {winnerScore}/100 overall. Split the budget: {winnerTech} at {winnerName} and {loserTech} at {loserName}.",
    },
    "fr": {
        "rec": "Prioriser le site {winner} ({winnerName}) : durabilité globale {winnerScore}/100 contre {loserScore}/100. Meilleur usage du budget : {winnerTech} à {winnerName} ; {loserName} convient mieux à : {loserTech}.",
        "tie": "Les deux sites obtiennent {winnerScore}/100. Répartir le budget : {winnerTech} à {winnerName} et {loserTech} à {loserName}.",
    },
    "ar": {
        "rec": "الأولوية للموقع {winner} ({winnerName}): مؤشر الاستدامة الشامل {winnerScore}/100 مقابل {loserScore}/100. أفضل استعمال للميزانية: {winnerTech} في {winnerName}، بينما يلائم موقع {loserName} مشروع: {loserTech}.",
        "tie": "يحصل الموقعان على {winnerScore}/100. يُقترح تقسيم الميزانية: {winnerTech} في {winnerName} و{loserTech} في {loserName}.",
    },
}

# ---------------------------------------------------------------------------
# Chat assistant (rule-based replies when no AI answers)
# ---------------------------------------------------------------------------
CHAT: dict[str, dict[str, str]] = {
    "areas": {
        "en": "Here are the wilayas where this project fits best at present, according to live data. They are circled on the map for review by your services.",
        "fr": "Voici les wilayas où ce projet convient le mieux à l'heure actuelle, d'après les données en direct. Elles sont entourées sur la carte pour examen par vos services.",
        "ar": "إليكم الولايات التي يلائمها هذا المشروع أكثر في الوقت الراهن، وفق البيانات المباشرة. وقد حُدِّدت بدوائر على الخريطة لتدرسها مصالحكم.",
    },
    "none": {
        "en": "No other wilaya fits this project well right now.",
        "fr": "Aucune autre wilaya ne convient bien à ce projet en ce moment.",
        "ar": "لا توجد حاليًا ولاية أخرى تلائم هذا المشروع جيدًا.",
    },
    "hello": {
        "en": "Good day. I am the MAWRED assistant, at the service of public decision-makers. How may I assist you regarding {project}?",
        "fr": "Bonjour. Je suis l'assistant de MAWRED, au service des décideurs publics. En quoi puis-je vous être utile concernant {project} ?",
        "ar": "مرحبًا بكم. أنا مساعد منصة مورد في خدمة صنّاع القرار العمومي. كيف يمكنني إفادتكم بخصوص {project}؟",
    },
    "info": {
        "en": "For {place}, the recommended project is {project}. The live scores are: solar {solar}, wind {wind} and water {water} out of 100. The detailed answer service is temporarily busy; please ask again in a moment, or ask in which other wilayas this project could be carried out.",
        "fr": "Pour {place}, le projet recommandé est {project}. Les scores en direct sont : solaire {solar}, éolien {wind} et eau {water} sur 100. Le service de réponses détaillées est momentanément occupé ; je vous invite à reposer votre question dans un instant, ou à demander dans quelles autres wilayas ce projet pourrait être réalisé.",
        "ar": "بالنسبة إلى {place}، المشروع الموصى به هو {project}. الدرجات المباشرة: الشمس {solar} والرياح {wind} والمياه {water} من 100. خدمة الإجابات المفصلة مشغولة مؤقتًا؛ نرجو إعادة طرح سؤالكم بعد لحظة، أو السؤال عن الولايات الأخرى التي يمكن إنجاز هذا المشروع فيها.",
    },
}

# ---------------------------------------------------------------------------
# Presets
# ---------------------------------------------------------------------------
PRESETS: list[dict[str, Any]] = [
    {"id": "adrar", "wilayaCode": "01", "lat": 27.87, "lon": -0.28,
     "tag": {"en": "Sahara solar + Kabertene wind", "fr": "Solaire saharien + éolien de Kabertene", "ar": "شمس الصحراء + رياح كابرتان"}},
    {"id": "algiers", "wilayaCode": "16", "lat": 36.75, "lon": 3.05,
     "tag": {"en": "Coastal metropolis", "fr": "Métropole côtière", "ar": "حاضرة ساحلية"}},
    {"id": "tizi", "wilayaCode": "15", "lat": 36.71, "lon": 4.05,
     "tag": {"en": "Forest & mountains", "fr": "Forêt et montagne", "ar": "غابات وجبال"}},
    {"id": "ghardaia", "wilayaCode": "47", "lat": 32.49, "lon": 3.67,
     "tag": {"en": "M'zab oasis / water", "fr": "Oasis du M'zab / eau", "ar": "واحة ميزاب / مياه"}},
    {"id": "biskra", "wilayaCode": "07", "lat": 34.85, "lon": 5.73,
     "tag": {"en": "Agrivoltaics (Ziban dates)", "fr": "Agrivoltaïsme (dattes des Ziban)", "ar": "زراعة كهروضوئية (تمور الزيبان)"}},
    {"id": "tamanrasset", "wilayaCode": "11", "lat": 22.79, "lon": 5.52,
     "tag": {"en": "Hoggar mega-solar / SKTM", "fr": "Méga-solaire du Hoggar / SKTM", "ar": "طاقة شمسية كبرى في الهقار / SKTM"}},
    {"id": "tindouf", "wilayaCode": "37", "lat": 27.67, "lon": -8.15,
     "tag": {"en": "Wind corridor / isolated grid", "fr": "Corridor éolien / réseau isolé", "ar": "رواق رياح / شبكة معزولة"}},
    {"id": "bejaia", "wilayaCode": "06", "lat": 36.75, "lon": 5.06,
     "tag": {"en": "Coast / desalination", "fr": "Côte / dessalement", "ar": "ساحل / تحلية"}},
]


def chat_rule_reply(lang: str, last: str, ctx: dict, show_areas: bool, *, greeting: bool) -> str:
    """Reply used when no AI answers: greetings, the place list, or the key facts of the analysis."""
    project = ctx.get("projectTitle") or TECH_LABELS.get(ctx.get("projectType") or "", {}).get(lang) or "—"
    if show_areas:
        return CHAT["areas"][lang]
    if greeting:
        return CHAT["hello"][lang].format(project=project)
    sc = ctx.get("scores") or {}
    return CHAT["info"][lang].format(place=ctx.get("place") or "—", project=project,
                                     solar=sc.get("solar", "—"), wind=sc.get("wind", "—"), water=sc.get("water", "—"))
