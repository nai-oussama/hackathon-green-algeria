"""Trilingual (EN / FR / Modern Standard Arabic) catalogue for the deterministic policy engine.

Templates use ``str.format`` placeholders filled by :mod:`ai_engine.advisor`:
``{place} {wilaya} {radiation} {windKmh} {solar} {windScore} {water} {fire} {h2} {capacity} {gwh}
{gas} {gasUsd} {homes} {jobs} {co2} {hectares} {desal} {payback} {year} {hub} {hubKm} {flagship}
{budget} {cumCo2} {cumGas}``.
"""

from __future__ import annotations

from typing import Any

PRIORITY_LEVELS: dict[str, dict[str, str]] = {
    "critical": {"en": "CRITICAL", "fr": "CRITIQUE", "ar": "حرجة"},
    "high": {"en": "HIGH PRIORITY", "fr": "PRIORITÉ HAUTE", "ar": "أولوية عالية"},
    "strategic": {"en": "STRATEGIC", "fr": "STRATÉGIQUE", "ar": "استراتيجية"},
}

TIMELINES: dict[str, tuple[str, str, str]] = {
    "en": ("Phase 1 · {y0} (months 0–6)", "Phase 2 · {y0}–{y1} (months 6–18)", "Phase 3 · {y2} → {year}"),
    "fr": ("Phase 1 · {y0} (mois 0–6)", "Phase 2 · {y0}–{y1} (mois 6–18)", "Phase 3 · {y2} → {year}"),
    "ar": ("المرحلة 1 · {y0} (الأشهر 0–6)", "المرحلة 2 · {y0}–{y1} (الأشهر 6–18)", "المرحلة 3 · {y2} ← {year}"),
}

PAYBACK_NONE: dict[str, str] = {"en": "not reached on financial flows alone", "fr": "non atteint sur les seuls flux financiers", "ar": "غير محقق بالتدفقات المالية وحدها"}

PLANS: dict[str, dict[str, dict[str, Any]]] = {
    # ------------------------------------------------------------------ Utility Solar PV
    "SOLAR_FARM": {
        "en": {
            "title": "{capacity} MW utility solar PV plant for {wilaya}",
            "summary": "{place} receives {radiation} MJ/m² of sunlight per day (solar score {solar}/100). A {budget} M DZD single-axis tracking PV plant of {capacity} MW would generate {gwh} GWh a year, free {gas} m³ of natural gas for export (≈ {gasUsd} USD) and pay back in {payback}, contributing directly to the 15,000 MW national renewable programme.",
            "agency": "Sonelgaz – Renewable Energies (SKTM), with CEREFE oversight",
            "theme": "15 GW national solar programme",
            "steps": [
                ("Site qualification & land", "Install a ground irradiance and soiling station, confirm the {solar}/100 solar score over 6 months and secure state land through the wilaya Domains directorate."),
                ("Tender, financing & grid study", "Launch a Sonelgaz/SKTM EPC tender for bifacial trackers with waterless robotic cleaning (≥ 50% local content) and run the GRTE connection study."),
                ("Build, connect & scale", "Commission {capacity} MW in blocks, connect to the nearest substation, train {jobs} local technicians and add battery storage to reach the {year} target under CEREFE monitoring."),
            ],
        },
        "fr": {
            "title": "Centrale solaire PV de {capacity} MW pour {wilaya}",
            "summary": "{place} reçoit {radiation} MJ/m² d'ensoleillement par jour (score solaire {solar}/100). Une centrale PV à trackers mono-axe de {capacity} MW, pour {budget} M DZD, produirait {gwh} GWh par an, libérerait {gas} m³ de gaz naturel pour l'export (≈ {gasUsd} USD) et serait amortie en {payback}, en contribution directe au programme national de 15 000 MW renouvelables.",
            "agency": "Sonelgaz – Énergies Renouvelables (SKTM), sous le suivi du CEREFE",
            "theme": "Programme solaire national de 15 GW",
            "steps": [
                ("Qualification du site et du foncier", "Installer une station de mesure d'irradiance et d'encrassement, confirmer le score solaire de {solar}/100 sur 6 mois et sécuriser le foncier public auprès de la direction des Domaines de la wilaya."),
                ("Appel d'offres, financement et étude réseau", "Lancer un appel d'offres EPC Sonelgaz/SKTM pour des trackers bifaciaux avec nettoyage robotisé à sec (≥ 50 % de contenu local) et mener l'étude de raccordement avec GRTE."),
                ("Construction, raccordement et montée en puissance", "Mettre en service les {capacity} MW par tranches, raccorder au poste le plus proche, former {jobs} techniciens locaux et ajouter du stockage par batteries pour atteindre l'objectif {year} sous le suivi du CEREFE."),
            ],
        },
        "ar": {
            "title": "محطة طاقة شمسية كهروضوئية بقدرة {capacity} ميغاواط لولاية {wilaya}",
            "summary": "تتلقى {place} ما مقداره {radiation} ميغاجول/م² من الإشعاع الشمسي يوميًا (مؤشر شمسي {solar}/100). ستنتج محطة كهروضوئية بمتتبعات أحادية المحور بقدرة {capacity} ميغاواط وبتكلفة {budget} مليون دج نحو {gwh} غيغاواط ساعي سنويًا، وتوفر {gas} م³ من الغاز الطبيعي للتصدير (≈ {gasUsd} دولار)، مع فترة استرداد تبلغ {payback}، مساهمةً مباشرة في البرنامج الوطني للطاقات المتجددة بقدرة 15000 ميغاواط.",
            "agency": "سونلغاز للطاقات المتجددة (SKTM) بمتابعة من محافظة الطاقات المتجددة والفعالية الطاقوية (CEREFE)",
            "theme": "البرنامج الوطني للطاقة الشمسية 15 غيغاواط",
            "steps": [
                ("تأهيل الموقع والعقار", "تركيب محطة لقياس الإشعاع والاتساخ، وتأكيد المؤشر الشمسي {solar}/100 على مدى 6 أشهر، وتأمين العقار العمومي لدى مديرية أملاك الدولة بالولاية."),
                ("المناقصة والتمويل ودراسة الشبكة", "إطلاق مناقصة إنجاز (EPC) عبر سونلغاز/SKTM لمتتبعات ثنائية الوجه مع تنظيف آلي جاف (محتوى محلي لا يقل عن 50%) وإجراء دراسة الربط مع مسير شبكة النقل GRTE."),
                ("الإنجاز والربط والتوسيع", "تشغيل الـ{capacity} ميغاواط على دفعات، وربطها بأقرب محطة تحويل، وتكوين {jobs} تقنيًا محليًا، وإضافة التخزين بالبطاريات لبلوغ هدف {year} تحت متابعة CEREFE."),
            ],
        },
    },
    # ------------------------------------------------------------------ Agrivoltaic Oasis Grid
    "AGRIVOLTAICS": {
        "en": {
            "title": "Agrivoltaic oasis grid for {wilaya}: {capacity} MW over {hectares} ha",
            "summary": "In {place}, elevated solar canopies cut crop evapotranspiration while producing power. A {budget} M DZD agrivoltaic grid of {capacity} MW would irrigate {hectares} ha with solar-pumped, AI-scheduled drip, generate {gwh} GWh a year and free {gas} m³ of gas — protecting {flagship} against heat and drought (water urgency {water}/100).",
            "agency": "Wilaya Agricultural Services Directorate (DSA) with ANRH and Sonelgaz",
            "theme": "Food–water–energy security in the oases",
            "steps": [
                ("Pilot plots & aquifer baseline", "Select pilot farms with the DSA and farmer cooperatives, map borehole levels and salinity with ANRH, and fix crop rotations suited to partial shade."),
                ("Canopy & smart-drip build-out", "Install 4–5 m high PV canopies, solar pumping and soil-moisture sensors; an AI scheduler doses subsurface drip to ET0 forecasts, cutting water use by about a third."),
                ("Grid export & cooperative scale-up", "Export surplus power to Sonelgaz, extend the model to {hectares} ha by {year} and create {jobs} farm and maintenance jobs through local cooperatives."),
            ],
        },
        "fr": {
            "title": "Réseau agrivoltaïque oasien pour {wilaya} : {capacity} MW sur {hectares} ha",
            "summary": "À {place}, des ombrières solaires surélevées réduisent l'évapotranspiration des cultures tout en produisant de l'électricité. Un réseau agrivoltaïque de {capacity} MW, pour {budget} M DZD, irriguerait {hectares} ha par goutte-à-goutte solaire piloté par IA, produirait {gwh} GWh par an et libérerait {gas} m³ de gaz, tout en protégeant {flagship} contre la chaleur et la sécheresse (urgence hydrique {water}/100).",
            "agency": "Direction des Services Agricoles (DSA) de la wilaya, avec l'ANRH et Sonelgaz",
            "theme": "Sécurité alimentaire, hydrique et énergétique des oasis",
            "steps": [
                ("Parcelles pilotes et état de la nappe", "Sélectionner des exploitations pilotes avec la DSA et les coopératives, cartographier niveaux et salinité des forages avec l'ANRH, et définir des rotations adaptées à l'ombrage partiel."),
                ("Ombrières et goutte-à-goutte intelligent", "Installer des ombrières PV à 4–5 m de hauteur, le pompage solaire et des sondes d'humidité ; un ordonnanceur IA dose le goutte-à-goutte enterré selon les prévisions d'ET0 et réduit la consommation d'eau d'environ un tiers."),
                ("Injection réseau et extension coopérative", "Injecter le surplus d'électricité sur le réseau Sonelgaz, étendre le modèle à {hectares} ha d'ici {year} et créer {jobs} emplois agricoles et de maintenance via les coopératives locales."),
            ],
        },
        "ar": {
            "title": "شبكة واحية للزراعة الكهروضوئية في {wilaya}: {capacity} ميغاواط على {hectares} هكتار",
            "summary": "في {place}، تخفّض المظلات الشمسية المرتفعة تبخر النتح لدى المحاصيل وتنتج الكهرباء في آن واحد. ستسقي شبكة كهروضوئية زراعية بقدرة {capacity} ميغاواط وبتكلفة {budget} مليون دج مساحة {hectares} هكتار بالري بالتقطير المدعوم بالضخ الشمسي والمبرمج بالذكاء الاصطناعي، وتنتج {gwh} غيغاواط ساعي سنويًا وتوفر {gas} م³ من الغاز، مع حماية {flagship} من الحرارة والجفاف (درجة الاستعجال المائي {water}/100).",
            "agency": "مديرية المصالح الفلاحية بالولاية بالتنسيق مع الوكالة الوطنية للموارد المائية (ANRH) وسونلغاز",
            "theme": "الأمن الغذائي والمائي والطاقوي في الواحات",
            "steps": [
                ("القطع النموذجية ووضعية الطبقة المائية", "اختيار مستثمرات نموذجية مع مديرية المصالح الفلاحية والتعاونيات، ورسم خرائط مستويات الآبار وملوحتها مع الوكالة الوطنية للموارد المائية، وتحديد دورات زراعية ملائمة للظل الجزئي."),
                ("تركيب المظلات والري الذكي بالتقطير", "تركيب مظلات كهروضوئية بارتفاع 4–5 أمتار مع الضخ الشمسي ومجسات رطوبة التربة؛ يتولى مُجدوِل بالذكاء الاصطناعي ضبط الري بالتقطير تحت السطحي وفق توقعات التبخر، مما يقلص استهلاك المياه بنحو الثلث."),
                ("التصدير إلى الشبكة والتوسع التعاوني", "ضخ فائض الكهرباء في شبكة سونلغاز، وتوسيع النموذج إلى {hectares} هكتار في أفق {year}، واستحداث {jobs} منصب شغل فلاحي وصيانة عبر التعاونيات المحلية."),
            ],
        },
    },
    # ------------------------------------------------------------------ Hybrid Wind-Solar
    "HYBRID_WIND_SOLAR": {
        "en": {
            "title": "{capacity} MW hybrid wind-solar plant for {wilaya}",
            "summary": "{place} combines strong sunshine ({radiation} MJ/m²/day) with a proven wind corridor ({windKmh} km/h at 100 m, wind score {windScore}/100). A {budget} M DZD hybrid plant of {capacity} MW would deliver {gwh} GWh a year around the clock, free {gas} m³ of gas and qualify as a green-hydrogen feedstock site (H₂ readiness {h2}/100).",
            "agency": "Sonelgaz with CEREFE and CDER; Sonatrach for green-hydrogen offtake",
            "theme": "Hybrid renewables & 40 TWh green-hydrogen roadmap",
            "steps": [
                ("Wind-mast campaign & micro-siting", "Erect a 100 m LiDAR/met-mast campaign with CDER, validate the {windScore}/100 wind score and micro-site turbines against sand-dune migration."),
                ("Hybrid EPC & shared connection", "Tender 60% wind / 40% PV on a single grid connection, sizing storage so that wind fills the evening and night when solar output drops."),
                ("Commissioning & hydrogen readiness", "Commission {capacity} MW, create {jobs} jobs and reserve land and water for a pilot electrolyser feeding {hub} ({hubKm} km) under the 40 TWh/year roadmap by {year}."),
            ],
        },
        "fr": {
            "title": "Centrale hybride éolien-solaire de {capacity} MW pour {wilaya}",
            "summary": "{place} associe un fort ensoleillement ({radiation} MJ/m²/jour) à un couloir éolien avéré ({windKmh} km/h à 100 m, score éolien {windScore}/100). Une centrale hybride de {capacity} MW, pour {budget} M DZD, fournirait {gwh} GWh par an de jour comme de nuit, libérerait {gas} m³ de gaz et constituerait un site d'approvisionnement pour l'hydrogène vert (maturité H₂ {h2}/100).",
            "agency": "Sonelgaz avec le CEREFE et le CDER ; Sonatrach pour l'enlèvement de l'hydrogène vert",
            "theme": "Renouvelables hybrides et feuille de route hydrogène vert de 40 TWh",
            "steps": [
                ("Campagne de mesure du vent et micro-implantation", "Déployer avec le CDER une campagne LiDAR/mât de mesure à 100 m, valider le score éolien de {windScore}/100 et implanter les éoliennes en tenant compte de la migration des dunes."),
                ("EPC hybride et raccordement mutualisé", "Lancer un appel d'offres 60 % éolien / 40 % PV sur un raccordement unique, en dimensionnant le stockage pour que le vent couvre la soirée et la nuit."),
                ("Mise en service et préparation hydrogène", "Mettre en service les {capacity} MW, créer {jobs} emplois et réserver foncier et eau pour un électrolyseur pilote desservant {hub} ({hubKm} km), dans le cadre de la feuille de route de 40 TWh/an d'ici {year}."),
            ],
        },
        "ar": {
            "title": "محطة هجينة رياح-شمس بقدرة {capacity} ميغاواط لولاية {wilaya}",
            "summary": "تجمع {place} بين إشعاع شمسي قوي ({radiation} ميغاجول/م²/يوم) ورواق رياح مثبت ({windKmh} كم/سا على ارتفاع 100 م، مؤشر الرياح {windScore}/100). ستوفر محطة هجينة بقدرة {capacity} ميغاواط وبتكلفة {budget} مليون دج نحو {gwh} غيغاواط ساعي سنويًا ليلًا ونهارًا، وتحرر {gas} م³ من الغاز، وتؤهل الموقع لتزويد مشاريع الهيدروجين الأخضر (جاهزية الهيدروجين {h2}/100).",
            "agency": "سونلغاز بالتنسيق مع CEREFE ومركز تنمية الطاقات المتجددة (CDER)، وسوناطراك لتسويق الهيدروجين الأخضر",
            "theme": "الطاقات المتجددة الهجينة وخارطة طريق الهيدروجين الأخضر 40 تيراواط ساعي",
            "steps": [
                ("حملة قياس الرياح واختيار المواقع الدقيقة", "إقامة حملة قياس بالليدار وصارية أرصاد بارتفاع 100 م مع مركز تنمية الطاقات المتجددة، والتحقق من مؤشر الرياح {windScore}/100، وتحديد مواقع التوربينات مع مراعاة زحف الكثبان الرملية."),
                ("إنجاز هجين وربط مشترك", "طرح مناقصة بنسبة 60% رياح و40% طاقة كهروضوئية على نقطة ربط واحدة، مع تحجيم التخزين بحيث تغطي الرياح فترتي المساء والليل."),
                ("التشغيل والجاهزية للهيدروجين", "تشغيل الـ{capacity} ميغاواط واستحداث {jobs} منصب شغل، وتخصيص العقار والمياه لمحلل كهربائي نموذجي يزود {hub} ({hubKm} كم) في إطار خارطة طريق 40 تيراواط ساعي سنويًا في أفق {year}."),
            ],
        },
    },
    # ------------------------------------------------------------------ Solar Desalination
    "SOLAR_DESALINATION": {
        "en": {
            "title": "Solar-powered desalination for {wilaya}: {desal} m³/day",
            "summary": "{place} lies on the coast where water demand outpaces rainfall (water urgency {water}/100). A {budget} M DZD solar-powered reverse-osmosis unit producing {desal} m³ of fresh water per day, driven by {capacity} MW of PV, would secure supply for the area, irrigate {hectares} ha of peri-urban farmland and avoid {gas} m³ of gas a year.",
            "agency": "Algerian Energy Company (AEC) with ADE and ANRH",
            "theme": "National desalination programme & water security",
            "steps": [
                ("Intake, outfall & demand study", "With ADE and ANRH, size demand, run the marine survey for the intake and brine outfall, and complete the environmental impact study."),
                ("Modular SWRO + PV construction", "Build {desal} m³/day of containerised SWRO with energy-recovery devices, powered by {capacity} MW of PV and grid back-up from Sonelgaz."),
                ("Network integration & reuse", "Connect to the ADE network, allocate a share to drip irrigation on {hectares} ha and scale capacity to meet the {year} demand forecast."),
            ],
        },
        "fr": {
            "title": "Dessalement solaire pour {wilaya} : {desal} m³/jour",
            "summary": "{place} se situe sur un littoral où la demande en eau dépasse la pluviométrie (urgence hydrique {water}/100). Une unité d'osmose inverse de {desal} m³ d'eau douce par jour, alimentée par {capacity} MW de PV pour {budget} M DZD, sécuriserait l'approvisionnement, irriguerait {hectares} ha de terres périurbaines et éviterait {gas} m³ de gaz par an.",
            "agency": "Algerian Energy Company (AEC) avec l'ADE et l'ANRH",
            "theme": "Programme national de dessalement et sécurité hydrique",
            "steps": [
                ("Prise d'eau, rejet et étude de la demande", "Avec l'ADE et l'ANRH, dimensionner la demande, réaliser l'étude marine de la prise d'eau et du rejet de saumure, et finaliser l'étude d'impact environnemental."),
                ("Construction modulaire OI + PV", "Construire {desal} m³/jour d'osmose inverse conteneurisée avec récupération d'énergie, alimentée par {capacity} MW de PV et un secours réseau Sonelgaz."),
                ("Intégration réseau et réutilisation", "Raccorder au réseau de l'ADE, affecter une part au goutte-à-goutte sur {hectares} ha et étendre la capacité pour répondre à la demande prévue en {year}."),
            ],
        },
        "ar": {
            "title": "تحلية مياه البحر بالطاقة الشمسية في {wilaya}: {desal} م³ يوميًا",
            "summary": "تقع {place} على شريط ساحلي يفوق فيه الطلب على المياه كمية التساقط (درجة الاستعجال المائي {water}/100). ستؤمّن وحدة تحلية بالتناضح العكسي تنتج {desal} م³ من المياه العذبة يوميًا، تعمل بـ{capacity} ميغاواط من الطاقة الكهروضوئية وبتكلفة {budget} مليون دج، التزويد بالماء للمنطقة، وتسقي {hectares} هكتار من الأراضي الفلاحية المحيطة بالمدن، وتجنّب استهلاك {gas} م³ من الغاز سنويًا.",
            "agency": "الشركة الجزائرية للطاقة (AEC) بالتنسيق مع الجزائرية للمياه (ADE) والوكالة الوطنية للموارد المائية (ANRH)",
            "theme": "البرنامج الوطني لتحلية مياه البحر والأمن المائي",
            "steps": [
                ("دراسة المأخذ والمصب والطلب", "تقدير الطلب مع الجزائرية للمياه والوكالة الوطنية للموارد المائية، وإنجاز الدراسة البحرية لمأخذ المياه ومصب المحلول الملحي، واستكمال دراسة التأثير البيئي."),
                ("إنجاز وحدات تناضح عكسي معيارية مع ألواح شمسية", "إنشاء {desal} م³/يوم من وحدات التناضح العكسي في حاويات مزودة بأنظمة استرجاع الطاقة، تعمل بـ{capacity} ميغاواط من الطاقة الكهروضوئية مع دعم من شبكة سونلغاز."),
                ("الإدماج في الشبكة وإعادة الاستعمال", "الربط بشبكة الجزائرية للمياه، وتخصيص حصة للري بالتقطير على {hectares} هكتار، ورفع القدرة لتلبية الطلب المتوقع في {year}."),
            ],
        },
    },
    # ------------------------------------------------------------------ Barrage Vert (steppe)
    "GREEN_DAM": {
        "en": {
            "title": "Barrage Vert AI fire-shield & reforestation for {wilaya}: {hectares} ha",
            "summary": "{place} sits on the desertification front of the steppe (water urgency {water}/100, fire risk {fire}/100). A {budget} M DZD Barrage Vert package would plant {hectares} ha of climate-resilient species fed by solar pumping from hill reservoirs, deploy AI fire-detection towers and store {co2} t of CO₂ a year at maturity — supporting the 2026–2027 expansion of 34,000+ ha.",
            "agency": "Direction Générale des Forêts (Barrage Vert programme) with Protection Civile",
            "theme": "Barrage Vert relaunch & fight against desertification",
            "steps": [
                ("Plot mapping & nursery contracts", "With the wilaya Forest Conservation, map degraded plots by satellite, prioritise sand-encroachment corridors and contract nurseries for Aleppo pine, carob, pistachio and fodder shrubs."),
                ("Planting, hill reservoirs & AI towers", "Plant {hectares} ha on drip strips fed by retenues collinaires and treated wastewater, and install solar-powered AI cameras linked to Protection Civile."),
                ("Pastoral co-management & monitoring", "Sign grazing-rest agreements with agro-pastoral communities, track survival and NDVI by satellite and extend the belt to the {year} target, creating {jobs} jobs."),
            ],
        },
        "fr": {
            "title": "Barrage Vert : bouclier anti-incendie IA et reboisement pour {wilaya} — {hectares} ha",
            "summary": "{place} se trouve sur le front de désertification de la steppe (urgence hydrique {water}/100, risque d'incendie {fire}/100). Un programme Barrage Vert de {budget} M DZD planterait {hectares} ha d'essences résilientes alimentées par pompage solaire depuis des retenues collinaires, déploierait des tours de détection d'incendie par IA et stockerait {co2} t de CO₂ par an à maturité, en appui à l'extension 2026–2027 de plus de 34 000 ha.",
            "agency": "Direction Générale des Forêts (programme Barrage Vert) avec la Protection Civile",
            "theme": "Relance du Barrage Vert et lutte contre la désertification",
            "steps": [
                ("Cartographie des parcelles et contrats de pépinières", "Avec la Conservation des forêts de la wilaya, cartographier par satellite les parcelles dégradées, prioriser les couloirs d'ensablement et contractualiser les pépinières (pin d'Alep, caroubier, pistachier, arbustes fourragers)."),
                ("Plantation, retenues collinaires et tours IA", "Planter {hectares} ha sur bandes irriguées au goutte-à-goutte alimentées par des retenues collinaires et des eaux usées épurées, et installer des caméras IA solaires reliées à la Protection Civile."),
                ("Cogestion pastorale et suivi", "Signer des accords de mise en repos des parcours avec les communautés agropastorales, suivre la survie et le NDVI par satellite et étendre la ceinture jusqu'à l'objectif {year}, avec {jobs} emplois créés."),
            ],
        },
        "ar": {
            "title": "السد الأخضر: درع ذكي ضد الحرائق وإعادة تشجير {hectares} هكتار في {wilaya}",
            "summary": "تقع {place} على جبهة التصحر في السهوب (درجة الاستعجال المائي {water}/100، خطر الحرائق {fire}/100). سيتيح برنامج للسد الأخضر بتكلفة {budget} مليون دج غرس {hectares} هكتار من الأنواع المقاومة للمناخ تُسقى بالضخ الشمسي من الحواجز المائية، ونشر أبراج للكشف عن الحرائق بالذكاء الاصطناعي، وتخزين {co2} طن من ثاني أكسيد الكربون سنويًا عند النضج، دعمًا لتوسعة 2026–2027 التي تتجاوز 34000 هكتار.",
            "agency": "المديرية العامة للغابات (برنامج السد الأخضر) بالتنسيق مع الحماية المدنية",
            "theme": "إعادة بعث السد الأخضر ومكافحة التصحر",
            "steps": [
                ("رسم خرائط القطع وعقود المشاتل", "رسم خرائط القطع المتدهورة بالأقمار الصناعية مع محافظة الغابات للولاية، وإعطاء الأولوية لممرات زحف الرمال، والتعاقد مع المشاتل لإنتاج الصنوبر الحلبي والخروب والفستق والشجيرات العلفية."),
                ("الغرس والحواجز المائية والأبراج الذكية", "غرس {hectares} هكتار على أشرطة مسقية بالتقطير من الحواجز المائية ومياه الصرف المعالجة، وتركيب كاميرات ذكية تعمل بالطاقة الشمسية مرتبطة بالحماية المدنية."),
                ("التسيير الرعوي التشاركي والمتابعة", "إبرام اتفاقيات لإراحة المراعي مع المجتمعات الفلاحية الرعوية، ومتابعة نسبة البقاء ومؤشر الغطاء النباتي بالأقمار الصناعية، وتوسيع الحزام حتى هدف {year} مع استحداث {jobs} منصب شغل."),
            ],
        },
    },
    # ------------------------------------------------------------------ Barrage Vert (Tell forests)
    "FOREST_SHIELD": {
        "en": {
            "title": "AI fire-shield & reforestation for the forests of {wilaya}",
            "summary": "{place} lies in one of Algeria's most fire-prone forest massifs (fire risk {fire}/100 today, fire-season risk {fireSeason}/100). A {budget} M DZD package would cover the forest with solar-powered AI smoke-detection towers wired to Protection Civile, restore {hectares} ha of burnt cork-oak and pine stands with fuel breaks, and store {co2} t of CO₂ a year once mature.",
            "agency": "Direction Générale des Forêts with Protection Civile",
            "theme": "Wildfire prevention & forest restoration",
            "steps": [
                ("Risk mapping & detection network design", "Map fuel load, slopes and past burn scars with the DGF and design a tower network so that every hectare is seen by two cameras."),
                ("AI towers, fuel breaks & water points", "Install solar AI cameras with sub-10-minute alerts to Protection Civile, open fuel breaks and fill hill water points before the July–September fire season."),
                ("Restoration & community brigades", "Replant {hectares} ha with cork oak, zeen oak and fire-resistant mosaics, train volunteer forest brigades and create {jobs} jobs by {year}."),
            ],
        },
        "fr": {
            "title": "Bouclier anti-incendie IA et reboisement pour les forêts de {wilaya}",
            "summary": "{place} se situe dans l'un des massifs forestiers les plus exposés aux incendies du pays (risque actuel {fire}/100, risque en saison des feux {fireSeason}/100). Un programme de {budget} M DZD couvrirait la forêt de tours solaires de détection de fumée par IA reliées à la Protection Civile, restaurerait {hectares} ha de subéraies et pinèdes incendiées avec des pare-feux, et stockerait {co2} t de CO₂ par an à maturité.",
            "agency": "Direction Générale des Forêts avec la Protection Civile",
            "theme": "Prévention des incendies et restauration forestière",
            "steps": [
                ("Cartographie du risque et conception du réseau de détection", "Cartographier la charge combustible, les pentes et les cicatrices d'incendies avec la DGF, puis concevoir un réseau de tours garantissant que chaque hectare soit vu par deux caméras."),
                ("Tours IA, pare-feux et points d'eau", "Installer des caméras IA solaires transmettant l'alerte en moins de 10 minutes à la Protection Civile, ouvrir des pare-feux et remplir les points d'eau avant la saison des feux de juillet à septembre."),
                ("Restauration et brigades citoyennes", "Replanter {hectares} ha en chêne-liège, chêne zéen et mosaïques résistantes au feu, former des brigades forestières bénévoles et créer {jobs} emplois d'ici {year}."),
            ],
        },
        "ar": {
            "title": "درع ذكي ضد الحرائق وإعادة تشجير غابات {wilaya}",
            "summary": "تقع {place} ضمن أحد أكثر الكتل الغابية عرضة للحرائق في الجزائر (خطر الحرائق حاليًا {fire}/100، وفي موسم الحرائق {fireSeason}/100). سيغطي برنامج بتكلفة {budget} مليون دج الغابة بأبراج ذكية للكشف عن الدخان تعمل بالطاقة الشمسية ومرتبطة بالحماية المدنية، ويعيد تأهيل {hectares} هكتار من غابات الفلين والصنوبر المحروقة مع فتح خنادق واقية من النار، ويخزن {co2} طن من ثاني أكسيد الكربون سنويًا عند النضج.",
            "agency": "المديرية العامة للغابات بالتنسيق مع الحماية المدنية",
            "theme": "الوقاية من حرائق الغابات وإعادة التأهيل الغابي",
            "steps": [
                ("رسم خرائط الخطر وتصميم شبكة الرصد", "رسم خرائط الحمولة النباتية القابلة للاشتعال والمنحدرات وآثار الحرائق السابقة مع المديرية العامة للغابات، وتصميم شبكة أبراج تضمن رصد كل هكتار بكاميرتين."),
                ("الأبراج الذكية والخنادق الواقية ونقاط المياه", "تركيب كاميرات ذكية تعمل بالطاقة الشمسية ترسل الإنذار إلى الحماية المدنية في أقل من 10 دقائق، وفتح الخنادق الواقية من النار وملء نقاط المياه قبل موسم الحرائق من جويلية إلى سبتمبر."),
                ("إعادة التشجير وفرق المتطوعين", "إعادة غرس {hectares} هكتار بالبلوط الفليني وبلوط الزان وفسيفساء نباتية مقاومة للنار، وتكوين فرق غابية تطوعية، واستحداث {jobs} منصب شغل في أفق {year}."),
            ],
        },
    },
    # ------------------------------------------------------------------ Onshore wind (override only)
    "WIND_FARM": {
        "en": {
            "title": "{capacity} MW onshore wind farm for {wilaya}",
            "summary": "{place} records {windKmh} km/h at hub height (wind score {windScore}/100). A {budget} M DZD wind farm of {capacity} MW would produce {gwh} GWh a year, mostly at night when solar plants are idle, and free {gas} m³ of natural gas for export.",
            "agency": "Sonelgaz with CEREFE and CDER",
            "theme": "Wind diversification of the energy mix",
            "steps": [
                ("Wind measurement campaign", "Install a 100 m met mast or LiDAR with CDER for 12 months and confirm the {windScore}/100 wind score."),
                ("Turbine tender & logistics", "Tender 4 MW-class turbines rated for sand and heat, and plan blade transport from the nearest port."),
                ("Construction & grid integration", "Build {capacity} MW in phases, connect with Sonelgaz and train {jobs} local technicians by {year}."),
            ],
        },
        "fr": {
            "title": "Parc éolien terrestre de {capacity} MW pour {wilaya}",
            "summary": "{place} enregistre {windKmh} km/h à hauteur de moyeu (score éolien {windScore}/100). Un parc éolien de {capacity} MW, pour {budget} M DZD, produirait {gwh} GWh par an, surtout la nuit lorsque les centrales solaires sont à l'arrêt, et libérerait {gas} m³ de gaz naturel pour l'export.",
            "agency": "Sonelgaz avec le CEREFE et le CDER",
            "theme": "Diversification éolienne du mix énergétique",
            "steps": [
                ("Campagne de mesure du vent", "Installer avec le CDER un mât de mesure de 100 m ou un LiDAR pendant 12 mois et confirmer le score éolien de {windScore}/100."),
                ("Appel d'offres turbines et logistique", "Lancer un appel d'offres pour des turbines de classe 4 MW adaptées au sable et à la chaleur, et planifier le transport des pales depuis le port le plus proche."),
                ("Construction et intégration réseau", "Construire les {capacity} MW par phases, raccorder avec Sonelgaz et former {jobs} techniciens locaux d'ici {year}."),
            ],
        },
        "ar": {
            "title": "مزرعة رياح برية بقدرة {capacity} ميغاواط لولاية {wilaya}",
            "summary": "تسجل {place} سرعة رياح تبلغ {windKmh} كم/سا على ارتفاع المحور (مؤشر الرياح {windScore}/100). ستنتج مزرعة رياح بقدرة {capacity} ميغاواط وبتكلفة {budget} مليون دج نحو {gwh} غيغاواط ساعي سنويًا، معظمها ليلًا حين تتوقف المحطات الشمسية، وتحرر {gas} م³ من الغاز الطبيعي للتصدير.",
            "agency": "سونلغاز بالتنسيق مع CEREFE ومركز تنمية الطاقات المتجددة (CDER)",
            "theme": "تنويع المزيج الطاقوي بطاقة الرياح",
            "steps": [
                ("حملة قياس الرياح", "تركيب صارية قياس بارتفاع 100 م أو جهاز ليدار مع مركز تنمية الطاقات المتجددة لمدة 12 شهرًا، وتأكيد مؤشر الرياح {windScore}/100."),
                ("مناقصة التوربينات والإمداد", "طرح مناقصة لتوربينات من فئة 4 ميغاواط مقاومة للرمال والحرارة، والتخطيط لنقل الشفرات من أقرب ميناء."),
                ("الإنجاز والإدماج في الشبكة", "إنجاز الـ{capacity} ميغاواط على مراحل، والربط مع سونلغاز، وتكوين {jobs} تقنيًا محليًا في أفق {year}."),
            ],
        },
    },
    # ------------------------------------------------------------------ Urban rooftop (override only)
    "URBAN_ROOFTOP": {
        "en": {
            "title": "Urban rooftop solar and water efficiency for {wilaya}",
            "summary": "{place} is a dense urban area with little open land. {capacity} MW of rooftop PV on public buildings for {budget} M DZD would generate {gwh} GWh a year, power {homes} homes and free {gas} m³ of gas, paired with smart water metering.",
            "agency": "APRUE and the wilaya, with Sonelgaz distribution",
            "theme": "Energy efficiency of public buildings",
            "steps": [
                ("Rooftop inventory", "Map the rooftops of schools, hospitals and administrations and check structures and shading."),
                ("Installation with net metering", "Install {capacity} MW under net-metering contracts with Sonelgaz distribution and deploy smart water meters."),
                ("Replication across the wilaya", "Publish savings on an open dashboard and extend the programme to all public buildings by {year}, creating {jobs} jobs."),
            ],
        },
        "fr": {
            "title": "Solaire en toiture et efficacité hydrique pour {wilaya}",
            "summary": "{place} est une zone urbaine dense disposant de peu de foncier libre. {capacity} MW de PV en toiture des bâtiments publics, pour {budget} M DZD, produiraient {gwh} GWh par an, alimenteraient {homes} foyers et libéreraient {gas} m³ de gaz, en complément de compteurs d'eau intelligents.",
            "agency": "APRUE et la wilaya, avec Sonelgaz Distribution",
            "theme": "Efficacité énergétique des bâtiments publics",
            "steps": [
                ("Inventaire des toitures", "Cartographier les toitures des écoles, hôpitaux et administrations et vérifier structures et ombrages."),
                ("Installation avec comptage net", "Installer {capacity} MW sous contrat de comptage net avec Sonelgaz Distribution et déployer des compteurs d'eau intelligents."),
                ("Généralisation dans la wilaya", "Publier les économies sur un tableau de bord ouvert et étendre le programme à tous les bâtiments publics d'ici {year}, avec {jobs} emplois créés."),
            ],
        },
        "ar": {
            "title": "الطاقة الشمسية على الأسطح والنجاعة المائية في {wilaya}",
            "summary": "تُعد {place} منطقة حضرية كثيفة قليلة العقار الشاغر. ستنتج {capacity} ميغاواط من الألواح الشمسية على أسطح المباني العمومية، بتكلفة {budget} مليون دج، نحو {gwh} غيغاواط ساعي سنويًا، وتزود {homes} مسكنًا بالكهرباء، وتحرر {gas} م³ من الغاز، مع تركيب عدادات مياه ذكية.",
            "agency": "الوكالة الوطنية لترقية وترشيد استعمال الطاقة (APRUE) والولاية، بالتنسيق مع سونلغاز للتوزيع",
            "theme": "النجاعة الطاقوية للمباني العمومية",
            "steps": [
                ("جرد الأسطح", "رسم خرائط أسطح المدارس والمستشفيات والإدارات والتحقق من الهياكل والتظليل."),
                ("التركيب مع العداد الصافي", "تركيب {capacity} ميغاواط بموجب عقود العداد الصافي مع سونلغاز للتوزيع، ونشر عدادات مياه ذكية."),
                ("التعميم عبر الولاية", "نشر الوفورات المحققة على لوحة متابعة مفتوحة، وتعميم البرنامج على كل المباني العمومية في أفق {year} مع استحداث {jobs} منصب شغل."),
            ],
        },
    },
}

# ---------------------------------------------------------------------------
# Local-context items (id, tone) -> text
# ---------------------------------------------------------------------------
CONTEXT: dict[str, dict[str, str]] = {
    "grid": {
        "en": "Grid: {gridLabel}. Connection to be studied with Sonelgaz (GRTE) before the tender.",
        "fr": "Réseau : {gridLabel}. Raccordement à étudier avec Sonelgaz (GRTE) avant l'appel d'offres.",
        "ar": "الشبكة: {gridLabel}. يجب دراسة الربط مع سونلغاز (GRTE) قبل طرح المناقصة.",
    },
    "grid_isolated": {
        "en": "Grid: {gridLabel}. Every MWh of PV here directly displaces diesel or gas gensets run by SKTM.",
        "fr": "Réseau : {gridLabel}. Chaque MWh solaire remplace ici directement des groupes diesel ou gaz exploités par SKTM.",
        "ar": "الشبكة: {gridLabel}. كل ميغاواط ساعي شمسي هنا يعوّض مباشرة مولدات الديزل أو الغاز التي تشغلها SKTM.",
    },
    "fire_alert": {
        "en": "Wildfire risk {fire}/100: alert level. Pre-position Protection Civile resources and enforce DGF fuel-break rules around the site.",
        "fr": "Risque d'incendie {fire}/100 : niveau d'alerte. Prépositionner les moyens de la Protection Civile et appliquer les règles de pare-feu de la DGF autour du site.",
        "ar": "خطر الحرائق {fire}/100: مستوى الإنذار. يجب تمركز وسائل الحماية المدنية مسبقًا وتطبيق قواعد الخنادق الواقية من النار للمديرية العامة للغابات حول الموقع.",
    },
    "fire_watch": {
        "en": "Wildfire risk {fire}/100: watch level during the July–September season; coordinate with Protection Civile.",
        "fr": "Risque d'incendie {fire}/100 : vigilance pendant la saison de juillet à septembre ; coordination avec la Protection Civile.",
        "ar": "خطر الحرائق {fire}/100: مستوى اليقظة خلال موسم جويلية–سبتمبر؛ التنسيق مع الحماية المدنية.",
    },
    "fire_low": {
        "en": "Wildfire risk {fire}/100: low fuel load; standard Protection Civile procedures are sufficient.",
        "fr": "Risque d'incendie {fire}/100 : faible charge combustible ; les procédures standard de la Protection Civile suffisent.",
        "ar": "خطر الحرائق {fire}/100: حمولة نباتية قابلة للاشتعال ضعيفة؛ تكفي الإجراءات الاعتيادية للحماية المدنية.",
    },
    "water_SOLAR_RO_DESALINATION": {
        "en": "Water urgency {water}/100. Recommended water shield: solar reverse-osmosis desalination (coastal site, {coastKm} km from the sea) with AEC and ADE.",
        "fr": "Urgence hydrique {water}/100. Bouclier hydrique recommandé : dessalement par osmose inverse solaire (site côtier, à {coastKm} km de la mer) avec l'AEC et l'ADE.",
        "ar": "الاستعجال المائي {water}/100. الدرع المائي الموصى به: تحلية مياه البحر بالتناضح العكسي بالطاقة الشمسية (موقع ساحلي على بعد {coastKm} كم من البحر) مع الشركة الجزائرية للطاقة والجزائرية للمياه.",
    },
    "water_SOLAR_AQUIFER_DRIP": {
        "en": "Water urgency {water}/100. Recommended water shield: solar aquifer pumping with AI-scheduled subsurface drip; register every borehole with ANRH to protect the fossil Albian aquifer.",
        "fr": "Urgence hydrique {water}/100. Bouclier hydrique recommandé : pompage solaire de la nappe et goutte-à-goutte enterré piloté par IA ; déclarer chaque forage à l'ANRH pour préserver l'aquifère fossile de l'Albien.",
        "ar": "الاستعجال المائي {water}/100. الدرع المائي الموصى به: ضخ شمسي من الطبقة المائية مع ري بالتقطير تحت السطحي مبرمج بالذكاء الاصطناعي؛ مع التصريح بكل بئر لدى الوكالة الوطنية للموارد المائية لحماية الطبقة الألبية الأحفورية.",
    },
    "water_HILL_RESERVOIRS_REUSE": {
        "en": "Water urgency {water}/100. Recommended water shield: stormwater hill reservoirs (retenues collinaires) and treated wastewater reuse, planned with ANRH.",
        "fr": "Urgence hydrique {water}/100. Bouclier hydrique recommandé : retenues collinaires pour les eaux pluviales et réutilisation des eaux usées épurées, planifiées avec l'ANRH.",
        "ar": "الاستعجال المائي {water}/100. الدرع المائي الموصى به: حواجز مائية لتجميع مياه الأمطار وإعادة استعمال المياه المستعملة المعالجة، بالتخطيط مع الوكالة الوطنية للموارد المائية.",
    },
    "heat": {
        "en": "Heat stress: {temp} °C peak cuts PV output by about {derate}%; specify heat-tolerant modules and wider row spacing for ventilation.",
        "fr": "Stress thermique : un pic de {temp} °C réduit la production PV d'environ {derate} % ; prévoir des modules tolérants à la chaleur et un espacement accru pour la ventilation.",
        "ar": "الإجهاد الحراري: ذروة {temp} °م تخفض إنتاج الألواح الكهروضوئية بنحو {derate}%؛ يجب اعتماد ألواح مقاومة للحرارة وتوسيع المسافة بين الصفوف للتهوية.",
    },
    "hydrogen": {
        "en": "Green-hydrogen readiness {h2}/100: {hub} export hub at {hubKm} km and SoutH2 corridor at {s2Km} km, in line with the 40 TWh/year roadmap (Sonatrach, CEREFE).",
        "fr": "Maturité hydrogène vert {h2}/100 : hub d'export de {hub} à {hubKm} km et corridor SoutH2 à {s2Km} km, conformément à la feuille de route de 40 TWh/an (Sonatrach, CEREFE).",
        "ar": "جاهزية الهيدروجين الأخضر {h2}/100: مركز التصدير {hub} على بعد {hubKm} كم وممر SoutH2 على بعد {s2Km} كم، انسجامًا مع خارطة طريق 40 تيراواط ساعي سنويًا (سوناطراك، CEREFE).",
    },
    "barrage_vert": {
        "en": "The site is {bvKm} km from the Barrage Vert axis: eligible for the DGF's 2026–2027 expansion programme.",
        "fr": "Le site est à {bvKm} km de l'axe du Barrage Vert : éligible au programme d'extension 2026–2027 de la DGF.",
        "ar": "يقع الموقع على بعد {bvKm} كم من محور السد الأخضر: مؤهل لبرنامج التوسعة 2026–2027 التابع للمديرية العامة للغابات.",
    },
    "anchor": {
        "en": "Local anchor: {flagship}.",
        "fr": "Ancrage local : {flagship}.",
        "ar": "الركيزة المحلية: {flagship}.",
    },
}

INSIGHTS: dict[str, tuple[str, str, str]] = {
    "en": (
        "Economics: {budget} M DZD returns {benefit} M DZD a year in gas, water and avoided losses; payback {payback}.",
        "Climate: {cumCo2} t of CO₂ avoided cumulatively by {year}, and {cumGas} million m³ of gas freed for export.",
        "Social: {jobs} jobs, {homes} households' electricity and {hectares} ha irrigated or reforested.",
    ),
    "fr": (
        "Économie : {budget} M DZD rapportent {benefit} M DZD par an en gaz, eau et pertes évitées ; amortissement {payback}.",
        "Climat : {cumCo2} t de CO₂ évitées en cumul d'ici {year} et {cumGas} millions de m³ de gaz libérés pour l'export.",
        "Social : {jobs} emplois, l'électricité de {homes} foyers et {hectares} ha irrigués ou reboisés.",
    ),
    "ar": (
        "الاقتصاد: يدرّ استثمار {budget} مليون دج عائدًا سنويًا قدره {benefit} مليون دج من الغاز والمياه والخسائر المتجنبة؛ فترة الاسترداد {payback}.",
        "المناخ: تجنب {cumCo2} طن من ثاني أكسيد الكربون تراكميًا في أفق {year}، وتحرير {cumGas} مليون م³ من الغاز للتصدير.",
        "الأثر الاجتماعي: {jobs} منصب شغل، وكهرباء {homes} أسرة، و{hectares} هكتار مسقية أو مشجرة.",
    ),
}

YEARS_WORD: dict[str, str] = {"en": "{v} years", "fr": "{v} ans", "ar": "{v} سنوات"}

COMPARE: dict[str, dict[str, str]] = {
    "en": {
        "rec": "{winnerName} leads with {winsW} of 5 categories (overall {winnerScore}/100 vs {loserScore}/100 for {loserName}). Prioritise {winnerTech} at {winnerName}; at {loserName}, {loserTech} remains the best local option.",
        "tie": "{nameA} and {nameB} are evenly matched (overall {scoreA}/100 vs {scoreB}/100). Deploy {techA} at {nameA} and {techB} at {nameB} as complementary projects.",
        "labels": {"solar": "Solar", "wind": "Wind", "waterShield": "Water shield", "wildfireSafety": "Wildfire safety", "gasSavings": "Gas savings"},
    },
    "fr": {
        "rec": "{winnerName} l'emporte sur {winsW} catégories sur 5 (global {winnerScore}/100 contre {loserScore}/100 pour {loserName}). Prioriser {winnerTech} à {winnerName} ; à {loserName}, {loserTech} reste la meilleure option locale.",
        "tie": "{nameA} et {nameB} sont à égalité (global {scoreA}/100 contre {scoreB}/100). Déployer {techA} à {nameA} et {techB} à {nameB} comme projets complémentaires.",
        "labels": {"solar": "Solaire", "wind": "Éolien", "waterShield": "Bouclier hydrique", "wildfireSafety": "Sécurité incendie", "gasSavings": "Gaz économisé"},
    },
    "ar": {
        "rec": "تتفوق {winnerName} في {winsW} من أصل 5 فئات (المؤشر العام {winnerScore}/100 مقابل {loserScore}/100 لـ{loserName}). تُعطى الأولوية لمشروع {winnerTech} في {winnerName}؛ أما في {loserName} فيبقى {loserTech} الخيار المحلي الأنسب.",
        "tie": "تتكافأ {nameA} و{nameB} (المؤشر العام {scoreA}/100 مقابل {scoreB}/100). يُنصح بإنجاز {techA} في {nameA} و{techB} في {nameB} كمشروعين متكاملين.",
        "labels": {"solar": "الطاقة الشمسية", "wind": "الرياح", "waterShield": "الدرع المائي", "wildfireSafety": "السلامة من الحرائق", "gasSavings": "الغاز الموفَّر"},
    },
}

PORTFOLIO_RATIONALE: dict[str, str] = {
    "en": "{name}: {pkg} — {driver}.",
    "fr": "{name} : {pkg} — {driver}.",
    "ar": "{name}: {pkg} — {driver}.",
}

PORTFOLIO_DRIVERS: dict[str, dict[str, str]] = {
    "solar": {"en": "solar score {v}/100", "fr": "score solaire {v}/100", "ar": "المؤشر الشمسي {v}/100"},
    "wind": {"en": "wind score {v}/100", "fr": "score éolien {v}/100", "ar": "مؤشر الرياح {v}/100"},
    "water": {"en": "water urgency {v}/100", "fr": "urgence hydrique {v}/100", "ar": "الاستعجال المائي {v}/100"},
    "reforestation": {"en": "fire-season risk {v}/100", "fr": "risque en saison des feux {v}/100", "ar": "خطر موسم الحرائق {v}/100"},
    "balanced": {"en": "overall sustainability {v}/100", "fr": "durabilité globale {v}/100", "ar": "مؤشر الاستدامة العام {v}/100"},
}
