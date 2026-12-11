"""Knowledge base for Algeria's 58 wilayas (2019 administrative division, codes 01–58).

Every wilaya carries:

* official code, English / French / Arabic names, seat centroid ``(lat, lon)`` and elevation;
* eco-climatic zone used by the scoring engine (``coastal_tell``, ``high_plateaus``,
  ``saharan_oasis``, ``deep_sahara``);
* Sonelgaz grid proximity tier (``rin_backbone`` 400/220 kV interconnected north,
  ``rin_regional`` interconnected but at the end of long 220 kV lines, ``piat`` the isolated
  Adrar–In Salah–Timimoun pole, ``sktm`` isolated diesel/gas mini-grids run by SKTM);
* a forest/maquis fuel-load factor (0 bare sand … 1 dense cork-oak / Aleppo-pine massif);
* a representative long-term climate profile (annual GHI, 100 m wind, rainfall, FAO-56 ET0,
  mean summer daily maximum) used by the 58-wilaya portfolio optimiser;
* a flagship local asset (trilingual) plus a list of key infrastructure.

Climate normals are rounded, literature-consistent values (NASA POWER / ONM / CDER wind atlas
orders of magnitude); they are planning-grade, not bankable resource assessments.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Literal

ClimateZone = Literal["coastal_tell", "high_plateaus", "saharan_oasis", "deep_sahara"]
GridTier = Literal["rin_backbone", "rin_regional", "piat", "sktm"]

CLIMATE_ZONES: tuple[str, ...] = ("coastal_tell", "high_plateaus", "saharan_oasis", "deep_sahara")
EARTH_RADIUS_KM = 6371.0088


@dataclass(frozen=True, slots=True)
class Wilaya:
    code: str
    name_en: str
    name_fr: str
    name_ar: str
    centroid: tuple[float, float]
    elevation_m: float
    climate_zone: ClimateZone
    grid_tier: GridTier
    fuel_load: float
    ghi_annual_mj: float
    wind100_annual_kmh: float
    precip_annual_mm: float
    et0_annual_mm: float
    tmax_summer_c: float
    flagship: dict[str, str]
    infrastructure: tuple[str, ...] = field(default=())

    def name(self, lang: str) -> str:
        return {"fr": self.name_fr, "ar": self.name_ar}.get(lang, self.name_en)

    @property
    def lat(self) -> float:
        return self.centroid[0]

    @property
    def lon(self) -> float:
        return self.centroid[1]


def _f(en: str, fr: str, ar: str) -> dict[str, str]:
    return {"en": en, "fr": fr, "ar": ar}


# fmt: off
WILAYAS: tuple[Wilaya, ...] = (
    Wilaya("01", "Adrar", "Adrar", "أدرار", (27.8743, -0.2939), 264, "deep_sahara", "piat", 0.03, 22.8, 30.5, 15, 2600, 46.5,
           _f("Kabertene wind farm and the Adrar solar hub", "le parc éolien de Kabertene et le pôle solaire d'Adrar", "مزرعة رياح كابرتن والقطب الشمسي لأدرار"),
           ("Kabertene 10.2 MW wind farm (Sonelgaz, 2014)", "Adrar–In Salah–Timimoun PIAT isolated grid", "Touat foggara oases", "Sbaa refinery")),
    Wilaya("02", "Chlef", "Chlef", "الشلف", (36.1650, 1.3345), 114, "coastal_tell", "rin_backbone", 0.60, 17.6, 14.0, 400, 1350, 38.5,
           _f("the irrigated Chelif plain and the port of Ténès", "la plaine irriguée du Chélif et le port de Ténès", "سهل الشلف المسقي وميناء تنس"),
           ("Chelif irrigated perimeter", "Oued Fodda dam", "Ténès fishing port")),
    Wilaya("03", "Laghouat", "Laghouat", "الأغواط", (33.8000, 2.8650), 765, "high_plateaus", "rin_regional", 0.30, 19.6, 21.5, 160, 1550, 38.5,
           _f("the Hassi R'Mel gas hub and its hybrid solar-gas power plant", "le hub gazier de Hassi R'Mel et sa centrale hybride solaire-gaz", "مركز حاسي الرمل الغازي ومحطته الهجينة شمس-غاز"),
           ("Hassi R'Mel gas field and compression hub", "Hassi R'Mel 150 MW hybrid solar-gas plant", "Barrage Vert southern edge")),
    Wilaya("04", "Oum El Bouaghi", "Oum El Bouaghi", "أم البواقي", (35.8775, 7.1135), 890, "high_plateaus", "rin_regional", 0.35, 18.2, 17.3, 380, 1250, 34.5,
           _f("the Ramsar wetlands of the Garaet and Chott Tinsilt", "les zones humides Ramsar des Garaet et du Chott Tinsilt", "الأراضي الرطبة المصنفة رامسار في القرعات وشط تينسيلت"),
           ("Chott Tinsilt and Garaet Guellif wetlands", "Ain M'lila industrial zone", "Cereal belt of the eastern high plains")),
    Wilaya("05", "Batna", "Batna", "باتنة", (35.5560, 6.1741), 1040, "high_plateaus", "rin_backbone", 0.70, 18.6, 16.6, 320, 1250, 34.5,
           _f("the Aurès cedar forests and Belezma National Park", "les cédraies des Aurès et le parc national de Belezma", "غابات الأرز في الأوراس والحديقة الوطنية لبلزمة"),
           ("Belezma National Park (Atlas cedar)", "Aurès forest belt", "Koudiat Medaouar dam")),
    Wilaya("06", "Bejaia", "Béjaïa", "بجاية", (36.7509, 5.0567), 10, "coastal_tell", "rin_backbone", 1.00, 16.6, 15.1, 800, 1100, 31.5,
           _f("the port of Béjaïa and the Akfadou–Gouraya forests", "le port de Béjaïa et les forêts de l'Akfadou et de Gouraya", "ميناء بجاية وغابات أكفادو وقورايا"),
           ("Port of Béjaïa (oil terminal and agri-food hub)", "Akfadou oak forest", "Gouraya National Park", "Tichy-Haf dam")),
    Wilaya("07", "Biskra", "Biskra", "بسكرة", (34.8504, 5.7280), 120, "saharan_oasis", "rin_backbone", 0.12, 20.2, 17.3, 140, 1850, 41.5,
           _f("the Ziban date palms and greenhouse vegetable belt", "les palmeraies des Ziban et la ceinture maraîchère sous serre", "واحات نخيل الزيبان وحزام الزراعة المحمية"),
           ("Ziban Deglet Nour palm groves", "Plasticulture greenhouse belt (El Ghrous, M'ziraa)", "Complexe Terminal / Albian boreholes")),
    Wilaya("08", "Bechar", "Béchar", "بشار", (31.6177, -2.2154), 780, "saharan_oasis", "rin_regional", 0.08, 21.0, 21.5, 90, 1950, 40.5,
           _f("the Saoura valley and the Djorf Torba dam", "la vallée de la Saoura et le barrage de Djorf Torba", "وادي الساورة وسد جرف التربة"),
           ("Djorf Torba dam", "Abadla irrigated perimeter", "Kenadsa coal heritage site")),
    Wilaya("09", "Blida", "Blida", "البليدة", (36.4700, 2.8300), 260, "coastal_tell", "rin_backbone", 0.85, 17.4, 13.0, 750, 1200, 35.0,
           _f("the Mitidja citrus plain and Chréa cedar National Park", "la plaine agrumicole de la Mitidja et le parc national de Chréa", "سهل متيجة للحمضيات والحديقة الوطنية للشريعة"),
           ("Mitidja irrigated plain", "Chréa National Park (Atlas cedar)", "Blida industrial zone")),
    Wilaya("10", "Bouira", "Bouira", "البويرة", (36.3750, 3.9000), 525, "coastal_tell", "rin_backbone", 0.80, 17.6, 14.0, 650, 1250, 36.5,
           _f("Djurdjura National Park and the Tilesdit dam", "le parc national du Djurdjura et le barrage de Tilesdit", "الحديقة الوطنية لجرجرة وسد تيليسديت"),
           ("Djurdjura National Park", "Tilesdit and Koudiat Acerdoune dams", "East–West motorway logistics corridor")),
    Wilaya("11", "Tamanrasset", "Tamanrasset", "تمنراست", (22.7850, 5.5228), 1320, "deep_sahara", "sktm", 0.02, 23.4, 20.5, 45, 2300, 35.5,
           _f("the In Salah–Tamanrasset water transfer and the Hoggar massif", "le transfert d'eau In Salah–Tamanrasset et le massif du Hoggar", "مشروع تحويل المياه عين صالح–تمنراست وكتلة الهقار"),
           ("In Salah–Tamanrasset 750 km water transfer", "SKTM isolated mini-grid", "Ahaggar National Park")),
    Wilaya("12", "Tebessa", "Tébessa", "تبسة", (35.4042, 8.1242), 960, "high_plateaus", "rin_regional", 0.45, 18.6, 17.6, 330, 1350, 34.5,
           _f("the Bled El Hadba phosphate project and the TransMed pipeline corridor", "le projet phosphatier de Bled El Hadba et le corridor du gazoduc TransMed", "مشروع الفوسفات بلاد الحدبة ورواق أنبوب ترانسمد"),
           ("Bled El Hadba / Djebel Onk phosphate complex", "TransMed (Enrico Mattei) gas pipeline", "Future SoutH2 hydrogen corridor to Tunisia")),
    Wilaya("13", "Tlemcen", "Tlemcen", "تلمسان", (34.8783, -1.3150), 800, "coastal_tell", "rin_backbone", 0.75, 18.0, 14.8, 500, 1300, 34.0,
           _f("the Honaïne and Souk Tlata desalination plants and the Tlemcen mountains", "les stations de dessalement de Honaïne et Souk Tlata et les monts de Tlemcen", "محطتا تحلية هنين وسوق الثلاثاء وجبال تلمسان"),
           ("Honaïne 200,000 m³/day SWRO plant", "Souk Tlata SWRO plant", "Tlemcen National Park")),
    Wilaya("14", "Tiaret", "Tiaret", "تيارت", (35.3711, 1.3170), 1080, "high_plateaus", "rin_backbone", 0.50, 18.8, 24.0, 400, 1300, 34.0,
           _f("the Sersou plateau wind corridor and cereal belt", "le couloir éolien du plateau du Sersou et sa ceinture céréalière", "رواق الرياح لهضبة السرسو وحزامها الحبوبي"),
           ("Sersou high-wind plateau", "Tiaret 220 kV node", "Cereal and horse-breeding belt (Chaouchaoua)")),
    Wilaya("15", "Tizi Ouzou", "Tizi Ouzou", "تيزي وزو", (36.7118, 4.0459), 200, "coastal_tell", "rin_backbone", 1.00, 16.8, 13.7, 850, 1150, 36.5,
           _f("the Kabylia forest belt (Yakouren, Djurdjura) and the Taksebt dam", "la ceinture forestière de Kabylie (Yakouren, Djurdjura) et le barrage de Taksebt", "الحزام الغابي لمنطقة القبائل (ياكورن، جرجرة) وسد تاقصبت"),
           ("Yakouren and Akfadou cork/zeen oak forests", "Taksebt dam and transfer to Algiers", "Azeffoun–Tigzirt coastline")),
    Wilaya("16", "Algiers", "Alger", "الجزائر", (36.7538, 3.0588), 50, "coastal_tell", "rin_backbone", 0.45, 16.9, 16.6, 600, 1150, 31.0,
           _f("the El Hamma desalination plant and the port of Algiers", "la station de dessalement d'El Hamma et le port d'Alger", "محطة تحلية الحامة وميناء الجزائر"),
           ("El Hamma 200,000 m³/day SWRO plant", "Port of Algiers", "Hamma 400 kV node and Sonelgaz headquarters")),
    Wilaya("17", "Djelfa", "Djelfa", "الجلفة", (34.6729, 3.2630), 1140, "high_plateaus", "rin_backbone", 0.45, 19.4, 21.5, 300, 1400, 34.5,
           _f("the Senalba forest and the core Barrage Vert belt", "la forêt de Sénalba et le cœur du Barrage Vert", "غابة سن الباء وقلب السد الأخضر"),
           ("Senalba Aleppo-pine forest", "Barrage Vert core belt", "Ain Oussera steppe rangelands")),
    Wilaya("18", "Jijel", "Jijel", "جيجل", (36.8200, 5.7667), 20, "coastal_tell", "rin_backbone", 1.00, 16.4, 14.8, 1100, 1050, 31.0,
           _f("the Djen Djen port and Taza National Park", "le port de Djen Djen et le parc national de Taza", "ميناء جن جن والحديقة الوطنية لتازة"),
           ("Djen Djen deep-water port", "Taza National Park (cork oak)", "Bellara steel complex")),
    Wilaya("19", "Setif", "Sétif", "سطيف", (36.1898, 5.4108), 1080, "high_plateaus", "rin_backbone", 0.50, 18.2, 16.2, 400, 1250, 34.5,
           _f("the eastern high-plains cereal belt and the Aïn Zada dam", "la ceinture céréalière des hautes plaines et le barrage d'Aïn Zada", "حزام الحبوب في الهضاب العليا وسد عين زادة"),
           ("Aïn Zada dam", "El Eulma trade hub", "Sétif 220 kV node")),
    Wilaya("20", "Saida", "Saïda", "سعيدة", (34.8303, 0.1517), 830, "high_plateaus", "rin_regional", 0.60, 19.0, 17.6, 350, 1350, 36.0,
           _f("the Saïda mountain forests and mineral springs", "les forêts des monts de Saïda et ses sources thermales", "غابات جبال سعيدة وينابيعها المعدنية"),
           ("Saïda mountains Aleppo-pine forests", "Mineral water springs", "Barrage Vert north-western fringe")),
    Wilaya("21", "Skikda", "Skikda", "سكيكدة", (36.8762, 6.9092), 20, "coastal_tell", "rin_backbone", 0.95, 16.6, 16.2, 750, 1100, 31.0,
           _f("the Skikda LNG and petrochemical export port", "le port exportateur de GNL et pétrochimique de Skikda", "ميناء سكيكدة لتصدير الغاز المسال والبتروكيماويات"),
           ("Skikda GL1K LNG complex", "Skikda refinery and petrochemical platform", "Collo massif forests")),
    Wilaya("22", "Sidi Bel Abbes", "Sidi Bel Abbès", "سيدي بلعباس", (35.1899, -0.6309), 480, "coastal_tell", "rin_backbone", 0.60, 18.2, 15.8, 380, 1350, 36.0,
           _f("the Mekerra cereal plain and the Sarno dam", "la plaine céréalière de la Mekerra et le barrage de Sarno", "سهل المكرة للحبوب وسد سارنو"),
           ("Mekerra plain", "Sarno dam", "Sidi Bel Abbès electronics industrial zone")),
    Wilaya("23", "Annaba", "Annaba", "عنابة", (36.9000, 7.7667), 10, "coastal_tell", "rin_backbone", 0.80, 16.8, 16.2, 650, 1100, 31.5,
           _f("the port of Annaba, the El Hadjar steel complex and the Edough forest", "le port d'Annaba, le complexe sidérurgique d'El Hadjar et la forêt de l'Edough", "ميناء عنابة ومركب الحجار للحديد والصلب وغابة الإيدوغ"),
           ("Port of Annaba (phosphate and ore terminal)", "El Hadjar steel complex", "Edough cork-oak massif")),
    Wilaya("24", "Guelma", "Guelma", "قالمة", (36.4621, 7.4261), 290, "coastal_tell", "rin_backbone", 0.85, 17.4, 13.7, 600, 1200, 36.0,
           _f("the Bouhamdane dam and the Beni Salah forest", "le barrage de Bouhamdane et la forêt de Beni Salah", "سد بوهمدان وغابة بني صالح"),
           ("Bouhamdane dam (Hammam Debagh)", "Beni Salah cork-oak forest", "Seybouse valley")),
    Wilaya("25", "Constantine", "Constantine", "قسنطينة", (36.3650, 6.6147), 640, "coastal_tell", "rin_backbone", 0.50, 17.6, 15.1, 520, 1250, 35.0,
           _f("the Constantine metropolitan grid node and the Beni Haroun water transfer", "le nœud électrique métropolitain de Constantine et le transfert de Beni Haroun", "العقدة الكهربائية لحاضرة قسنطينة وتحويل مياه بني هارون"),
           ("Constantine 400/220 kV node", "Beni Haroun drinking-water transfer", "Aïn Smara industrial zone")),
    Wilaya("26", "Medea", "Médéa", "المدية", (36.2642, 2.7539), 980, "coastal_tell", "rin_backbone", 0.70, 17.8, 15.1, 650, 1250, 33.0,
           _f("the Titteri highlands orchards and vineyards", "les vergers et vignobles des hautes terres du Titteri", "بساتين وكروم مرتفعات التيطري"),
           ("Titteri highlands orchards", "Ksar El Boukhari steppe gateway", "Médéa–Blida forest corridor")),
    Wilaya("27", "Mostaganem", "Mostaganem", "مستغانم", (35.9312, 0.0891), 100, "coastal_tell", "rin_backbone", 0.50, 17.6, 16.2, 350, 1250, 31.5,
           _f("the Sonaghter desalination plant and the coastal vegetable belt", "la station de dessalement de Sonaghter et la ceinture maraîchère littorale", "محطة تحلية صونَغتر وحزام الخضروات الساحلي"),
           ("Sonaghter 200,000 m³/day SWRO plant", "Coastal vegetable belt", "Port of Mostaganem")),
    Wilaya("28", "M'Sila", "M'Sila", "المسيلة", (35.7058, 4.5419), 470, "high_plateaus", "rin_regional", 0.30, 19.0, 17.3, 220, 1450, 38.5,
           _f("the Chott El Hodna basin and the Hodna steppe", "le bassin du Chott El Hodna et la steppe du Hodna", "حوض شط الحضنة وسهوب الحضنة"),
           ("Chott El Hodna Ramsar wetland", "Hodna steppe rangelands", "M'Sila 220 kV node and power plant")),
    Wilaya("29", "Mascara", "Mascara", "معسكر", (35.3967, 0.1400), 590, "coastal_tell", "rin_backbone", 0.55, 18.0, 15.1, 400, 1300, 35.5,
           _f("the Ghriss plain olive groves and the Bouhanifia dam", "les oliveraies de la plaine de Ghriss et le barrage de Bouhanifia", "زياتين سهل غريس وسد بوحنيفية"),
           ("Ghriss plain olive groves", "Bouhanifia and Fergoug dams", "Beni Chougrane mountains")),
    Wilaya("30", "Ouargla", "Ouargla", "ورقلة", (31.9493, 5.3250), 140, "saharan_oasis", "rin_regional", 0.10, 20.8, 20.5, 45, 2100, 43.5,
           _f("the Hassi Messaoud oil field and the Albian aquifer oases", "le champ pétrolier de Hassi Messaoud et les oasis de l'aquifère albien", "حقل حاسي مسعود النفطي وواحات الطبقة المائية الألبية"),
           ("Hassi Messaoud oil field", "Albian (Continental Intercalaire) boreholes", "Ouargla palm groves", "Hassi Messaoud 220 kV node")),
    Wilaya("31", "Oran", "Oran", "وهران", (35.6971, -0.6308), 100, "coastal_tell", "rin_backbone", 0.45, 17.6, 17.3, 380, 1250, 31.5,
           _f("the Arzew LNG and petrochemical hub and the El Magtaa desalination plant", "le pôle GNL et pétrochimique d'Arzew et la station de dessalement d'El Magtaa", "قطب أرزيو للغاز المسال والبتروكيماويات ومحطة تحلية المقطع"),
           ("Arzew–Bethioua LNG/ammonia export hub", "El Magtaa 500,000 m³/day SWRO plant", "Port of Oran")),
    Wilaya("32", "El Bayadh", "El Bayadh", "البيض", (33.6831, 1.0192), 1310, "high_plateaus", "rin_regional", 0.35, 19.8, 24.5, 290, 1400, 34.0,
           _f("the El Bayadh high-wind steppe corridor", "le couloir éolien steppique d'El Bayadh", "رواق الرياح السهبي للبيض"),
           ("High-wind steppe corridor (Ksour mountains)", "Barrage Vert western belt", "Alfa grass rangelands")),
    Wilaya("33", "Illizi", "Illizi", "إليزي", (26.4833, 8.4667), 560, "deep_sahara", "sktm", 0.02, 22.6, 16.6, 25, 2500, 41.0,
           _f("the In Amenas gas complex and the Tassili n'Ajjer", "le complexe gazier d'In Amenas et le Tassili n'Ajjer", "مركب عين أمناس الغازي والطاسيلي ناجر"),
           ("In Amenas gas complex", "Tassili n'Ajjer National Park", "SKTM isolated mini-grid")),
    Wilaya("34", "Bordj Bou Arreridj", "Bordj Bou Arréridj", "برج بوعريريج", (36.0731, 4.7611), 930, "high_plateaus", "rin_backbone", 0.60, 18.0, 15.8, 380, 1250, 35.0,
           _f("the Bordj Bou Arréridj electronics manufacturing cluster", "le pôle de fabrication électronique de Bordj Bou Arréridj", "قطب الصناعات الإلكترونية ببرج بوعريريج"),
           ("Electronics and appliance manufacturing cluster", "Bibans mountains forests", "East–West motorway")),
    Wilaya("35", "Boumerdes", "Boumerdès", "بومرداس", (36.7664, 3.4772), 30, "coastal_tell", "rin_backbone", 0.75, 16.9, 15.1, 700, 1150, 31.5,
           _f("the Cap Djinet power station and the eastern Mitidja", "la centrale de Cap Djinet et la Mitidja orientale", "محطة رأس جنات الكهربائية ومتيجة الشرقية"),
           ("Cap Djinet thermal power station", "Eastern Mitidja farmland", "Cap Djinet SWRO plant")),
    Wilaya("36", "El Tarf", "El Tarf", "الطارف", (36.7672, 8.3138), 20, "coastal_tell", "rin_backbone", 1.00, 16.8, 14.4, 900, 1100, 33.0,
           _f("El Kala National Park and its cork-oak forests", "le parc national d'El Kala et ses subéraies", "الحديقة الوطنية للقالة وغابات الفلين"),
           ("El Kala National Park (UNESCO biosphere reserve)", "Cork-oak forests", "Mexa dam")),
    Wilaya("37", "Tindouf", "Tindouf", "تندوف", (27.6711, -8.1474), 430, "deep_sahara", "sktm", 0.02, 22.4, 28.5, 40, 2450, 44.0,
           _f("the Gara Djebilet iron ore project and the Tindouf wind corridor", "le projet de minerai de fer de Gara Djebilet et le couloir éolien de Tindouf", "مشروع حديد غار جبيلات ورواق الرياح بتندوف"),
           ("Gara Djebilet iron ore mine", "Gara Djebilet–Béchar mining railway", "Tindouf wind corridor")),
    Wilaya("38", "Tissemsilt", "Tissemsilt", "تيسمسيلت", (35.6072, 1.8109), 880, "high_plateaus", "rin_regional", 0.75, 18.4, 16.2, 450, 1250, 34.5,
           _f("the Ouarsenis cedar forest of Theniet El Had", "la cédraie de l'Ouarsenis à Theniet El Had", "غابة أرز الونشريس بثنية الحد"),
           ("Theniet El Had National Park (Atlas cedar)", "Ouarsenis massif", "Koudiat Rosfa dam")),
    Wilaya("39", "El Oued", "El Oued", "الوادي", (33.3683, 6.8674), 70, "saharan_oasis", "rin_regional", 0.08, 20.6, 16.9, 75, 2000, 42.0,
           _f("the Souf ghout palm groves and centre-pivot potato farms", "les palmeraies en ghout du Souf et les pivots de pomme de terre", "غيطان نخيل وادي سوف ومزارع البطاطا بالرش المحوري"),
           ("Souf ghout palm groves", "Centre-pivot potato belt", "Complexe Terminal aquifer (rising water table)")),
    Wilaya("40", "Khenchela", "Khenchela", "خنشلة", (35.4358, 7.1433), 1150, "high_plateaus", "rin_regional", 0.80, 18.6, 16.6, 400, 1250, 34.0,
           _f("the Aurès-Nemamcha forests of Beni Oudjana", "les forêts des Aurès-Nemamcha à Beni Oudjana", "غابات الأوراس-النمامشة في بني وجانة"),
           ("Beni Oudjana and Chelia cedar forests", "Aurès forest belt", "Babar dam")),
    Wilaya("41", "Souk Ahras", "Souk Ahras", "سوق أهراس", (36.2864, 7.9511), 680, "coastal_tell", "rin_backbone", 0.90, 17.4, 14.4, 650, 1200, 34.5,
           _f("the Medjerda valley forests", "les forêts de la vallée de la Medjerda", "غابات وادي مجردة"),
           ("Medjerda valley", "Ouled Bechih cork-oak forests", "Ain Dalia dam")),
    Wilaya("42", "Tipaza", "Tipaza", "تيبازة", (36.5894, 2.4475), 20, "coastal_tell", "rin_backbone", 0.70, 17.0, 15.8, 600, 1150, 31.0,
           _f("the Fouka desalination plant and the western Mitidja", "la station de dessalement de Fouka et la Mitidja occidentale", "محطة تحلية فوكة ومتيجة الغربية"),
           ("Fouka 120,000 m³/day SWRO plant", "Western Mitidja farmland", "Chenoua coastal forest")),
    Wilaya("43", "Mila", "Mila", "ميلة", (36.4503, 6.2644), 470, "coastal_tell", "rin_backbone", 0.70, 17.4, 14.0, 600, 1200, 35.5,
           _f("the Beni Haroun dam, Algeria's largest reservoir", "le barrage de Beni Haroun, le plus grand réservoir du pays", "سد بني هارون، أكبر خزان مائي في الجزائر"),
           ("Beni Haroun dam (~1 billion m³)", "Beni Haroun transfer system", "Mila cereal hills")),
    Wilaya("44", "Ain Defla", "Aïn Defla", "عين الدفلى", (36.2639, 1.9679), 280, "coastal_tell", "rin_backbone", 0.70, 17.6, 13.3, 550, 1300, 38.0,
           _f("the Chelif valley potato belt and the Ghrib dam", "la ceinture de pomme de terre de la vallée du Chélif et le barrage du Ghrib", "حزام البطاطا في وادي الشلف وسد غريب"),
           ("Upper Chelif irrigated perimeter", "Ghrib dam", "Zaccar forests")),
    Wilaya("45", "Naama", "Naâma", "النعامة", (33.2667, -0.3167), 1170, "high_plateaus", "rin_regional", 0.30, 20.0, 23.5, 200, 1450, 35.5,
           _f("the western Barrage Vert belt and the Naâma solar plant", "le Barrage Vert occidental et la centrale solaire de Naâma", "الحزام الغربي للسد الأخضر والمحطة الشمسية للنعامة"),
           ("Naâma 20 MW PV plant", "Barrage Vert western belt", "Chott Ech Chergui")),
    Wilaya("46", "Ain Temouchent", "Aïn Témouchent", "عين تموشنت", (35.2971, -1.1400), 250, "coastal_tell", "rin_backbone", 0.45, 17.8, 16.9, 400, 1250, 32.0,
           _f("the Chatt El Hilal desalination plant and the Terga power station", "la station de dessalement de Chatt El Hilal et la centrale de Terga", "محطة تحلية شط الهلال ومحطة ترقة الكهربائية"),
           ("Chatt El Hilal 200,000 m³/day SWRO plant", "Terga 1,200 MW CCGT", "Beni Saf port")),
    Wilaya("47", "Ghardaia", "Ghardaïa", "غرداية", (32.4909, 3.6735), 530, "saharan_oasis", "rin_regional", 0.08, 21.0, 17.6, 70, 1950, 40.5,
           _f("the M'zab valley palm groves and the CDER solar research unit", "les palmeraies de la vallée du M'zab et l'unité de recherche solaire du CDER", "واحات وادي ميزاب ووحدة البحث في الطاقة الشمسية التابعة لمركز تنمية الطاقات المتجددة"),
           ("M'zab valley (UNESCO)", "URAER/CDER solar research unit and Oued Nechou PV test plant", "Albian boreholes and palm groves")),
    Wilaya("48", "Relizane", "Relizane", "غليزان", (35.7373, 0.5559), 80, "coastal_tell", "rin_backbone", 0.45, 17.8, 14.4, 330, 1350, 38.0,
           _f("the lower Chelif plain and the Gargar dam", "la plaine du Bas-Chélif et le barrage de Gargar", "سهل الشلف الأسفل وسد قرقار"),
           ("Gargar dam", "Lower Chelif irrigated perimeter", "Relizane 220 kV node")),
    Wilaya("49", "Timimoun", "Timimoun", "تيميمون", (29.2639, 0.2310), 300, "saharan_oasis", "piat", 0.04, 22.2, 27.0, 15, 2500, 45.0,
           _f("the Gourara foggara oases and the Timimoun gas field", "les oasis à foggaras du Gourara et le champ gazier de Timimoun", "واحات الفقارات بقورارة وحقل تيميمون الغازي"),
           ("Gourara foggara oases", "Timimoun gas field", "PIAT isolated grid")),
    Wilaya("50", "Bordj Badji Mokhtar", "Bordj Badji Mokhtar", "برج باجي مختار", (21.3280, 0.9480), 400, "deep_sahara", "sktm", 0.01, 23.8, 24.5, 10, 2700, 44.0,
           _f("the Tanezrouft border hub", "le pôle frontalier du Tanezrouft", "القطب الحدودي لتنزروفت"),
           ("Tanezrouft desert basin", "SKTM isolated mini-grid", "Trans-Saharan border crossing")),
    Wilaya("51", "Ouled Djellal", "Ouled Djellal", "أولاد جلال", (34.4200, 5.0700), 200, "saharan_oasis", "rin_regional", 0.10, 20.2, 17.3, 120, 1900, 41.5,
           _f("the Deglet Nour palm groves of the western Ziban", "les palmeraies Deglet Nour des Ziban occidentaux", "واحات دقلة نور في الزيبان الغربية"),
           ("Western Ziban Deglet Nour groves", "Ouled Djellal sheep rangelands", "Albian boreholes")),
    Wilaya("52", "Beni Abbes", "Béni Abbès", "بني عباس", (30.1300, -2.1700), 500, "saharan_oasis", "rin_regional", 0.04, 21.8, 23.0, 40, 2200, 43.5,
           _f("the Saoura oases and the Grand Erg Occidental", "les oasis de la Saoura et le Grand Erg occidental", "واحات الساورة والعرق الغربي الكبير"),
           ("Saoura valley oases", "Grand Erg Occidental", "Kerzaz palm groves")),
    Wilaya("53", "In Salah", "In Salah", "عين صالح", (27.1970, 2.4830), 290, "deep_sahara", "piat", 0.02, 22.8, 27.5, 15, 2700, 46.0,
           _f("the In Salah gas fields and the head of the Tamanrasset water transfer", "les champs gaziers d'In Salah et la tête du transfert d'eau vers Tamanrasset", "حقول الغاز بعين صالح ومنطلق تحويل المياه نحو تمنراست"),
           ("In Salah Gas (Krechba, Teguentour)", "Water transfer well field to Tamanrasset", "PIAT isolated grid")),
    Wilaya("54", "In Guezzam", "In Guezzam", "عين قزام", (19.5670, 5.7670), 400, "deep_sahara", "sktm", 0.01, 24.0, 22.0, 15, 2600, 42.5,
           _f("the Trans-Saharan highway gateway to Niger", "la porte de la Transsaharienne vers le Niger", "بوابة الطريق العابر للصحراء نحو النيجر"),
           ("Trans-Saharan highway (RN1)", "SKTM isolated mini-grid", "Niger border trade post")),
    Wilaya("55", "Touggourt", "Touggourt", "تقرت", (33.1050, 6.0600), 75, "saharan_oasis", "rin_regional", 0.10, 20.6, 17.3, 60, 2000, 42.5,
           _f("the Oued Righ palm groves", "les palmeraies de l'Oued Righ", "واحات وادي ريغ"),
           ("Oued Righ palm-grove chain", "Oued Righ drainage canal", "Touggourt 220 kV node")),
    Wilaya("56", "Djanet", "Djanet", "جانت", (24.5540, 9.4850), 1050, "deep_sahara", "sktm", 0.02, 23.0, 15.8, 15, 2300, 38.0,
           _f("the Tassili n'Ajjer and Djanet's isolated mini-grid", "le Tassili n'Ajjer et le mini-réseau isolé de Djanet", "الطاسيلي ناجر والشبكة المعزولة لجانت"),
           ("Tassili n'Ajjer (UNESCO)", "SKTM isolated mini-grid", "Djanet airport tourism hub")),
    Wilaya("57", "El M'Ghair", "El M'Ghair", "المغير", (33.9500, 5.9200), 20, "saharan_oasis", "rin_regional", 0.10, 20.4, 17.3, 80, 1950, 42.5,
           _f("the northern Oued Righ palm groves and Chott Merouane", "les palmeraies du nord de l'Oued Righ et le Chott Merouane", "واحات شمال وادي ريغ وشط مروان"),
           ("Northern Oued Righ palm groves", "Chott Merouane", "Complexe Terminal boreholes")),
    Wilaya("58", "El Meniaa", "El Meniaa", "المنيعة", (30.5800, 2.8800), 400, "saharan_oasis", "rin_regional", 0.06, 21.6, 21.0, 40, 2100, 41.5,
           _f("the Albian-irrigated centre-pivot farms of El Meniaa", "les fermes à pivot irriguées par l'Albien d'El Meniaa", "مزارع الرش المحوري المسقية من الطبقة الألبية بالمنيعة"),
           ("Albian-irrigated cereal pivots (Hassi Gara)", "El Meniaa palm groves", "RN1 Trans-Saharan axis")),
)
# fmt: on

WILAYAS_BY_CODE: dict[str, Wilaya] = {w.code: w for w in WILAYAS}

# Oasis & irrigated-plain wilayas where elevated agrivoltaic canopies are agronomically proven:
# Ziban (Biskra, Ouled Djellal), Souf (El Oued), M'zab (Ghardaïa, El Meniaa), Ouargla / Oued Righ
# (Touggourt, El M'Ghair) and the Mitidja plain (Blida, Algiers, Boumerdès, Tipaza).
AGRIVOLTAIC_ZONES: frozenset[str] = frozenset({"07", "39", "47", "30", "51", "55", "57", "58", "09", "16", "35", "42"})
MITIDJA_WILAYAS: frozenset[str] = frozenset({"09", "16", "35", "42"})

# Proven wind corridors (CDER / ONM wind atlas): bonus points at full resource.
WIND_CORRIDORS: dict[str, float] = {
    "01": 12.0,  # Adrar – Kabertene
    "37": 10.0,  # Tindouf
    "53": 8.0,   # In Salah
    "49": 8.0,   # Timimoun – Gourara
    "14": 7.0,   # Tiaret – Sersou
    "32": 7.0,   # El Bayadh
    "45": 6.0,   # Naâma
    "17": 5.0,   # Djelfa
    "03": 5.0,   # Laghouat
    "52": 5.0,   # Béni Abbès
    "08": 4.0,   # Béchar
    "50": 4.0,   # Bordj Badji Mokhtar
    "11": 3.0,   # Tamanrasset
}

# Northern forest / maquis massifs (Kabylia, Babors, Numidian cork-oak belt, Aurès).
FOREST_MASSIF_WILAYAS: frozenset[str] = frozenset({"06", "09", "10", "15", "18", "21", "23", "24", "36", "40", "41", "05", "38"})

# Green-hydrogen export & industrial hubs.
EXPORT_HUBS: dict[str, tuple[float, float]] = {
    "Arzew": (35.8600, -0.3100),
    "Skikda": (36.8800, 6.9100),
    "Bejaia": (36.7600, 5.0800),
}

# SoutH2 Corridor (Algeria → Tunisia → Italy → Austria → Germany): Algerian onshore segment, modelled
# along the TransMed route from the Hassi R'Mel hub to the Tunisian border at Oued Saf Saf.
SOUTH2_CORRIDOR: tuple[tuple[float, float], ...] = ((32.93, 3.27), (33.70, 4.80), (34.40, 6.40), (34.95, 8.25))

# Barrage Vert axis (west → east), the 1970s Green Dam belt across the steppe.
BARRAGE_VERT_AXIS: tuple[tuple[float, float], ...] = (
    (33.2, -1.6), (33.4, -0.3), (33.7, 1.0), (34.3, 2.2), (34.7, 3.3), (34.9, 4.6), (35.0, 5.6), (35.0, 6.8), (35.1, 8.2),
)

# Simplified Algerian Mediterranean coastline (west → east).
COASTLINE: tuple[tuple[float, float], ...] = (
    (35.08, -2.20), (35.10, -1.86), (35.30, -1.38), (35.58, -1.10), (35.77, -0.80), (35.71, -0.64), (35.86, -0.31),
    (35.93, 0.07), (36.20, 0.60), (36.51, 1.31), (36.61, 2.19), (36.59, 2.45), (36.77, 3.06), (36.92, 3.91),
    (36.89, 4.42), (36.76, 5.08), (36.82, 5.77), (37.00, 6.57), (36.88, 6.91), (37.07, 7.38), (36.90, 7.77),
    (36.90, 8.44), (36.95, 8.62),
)

GRID_TIER_LABELS: dict[str, dict[str, str]] = {
    "rin_backbone": _f("interconnected national grid (RIN) backbone", "dorsale du réseau interconnecté national (RIN)", "العمود الفقري للشبكة الوطنية المترابطة"),
    "rin_regional": _f("interconnected grid (RIN), long regional 220 kV lines", "réseau interconnecté (RIN), longues lignes régionales 220 kV", "الشبكة المترابطة عبر خطوط جهوية طويلة 220 ك.ف"),
    "piat": _f("Adrar–In Salah–Timimoun isolated pole (PIAT)", "pôle isolé Adrar–In Salah–Timimoun (PIAT)", "القطب المعزول أدرار–عين صالح–تيميمون"),
    "sktm": _f("isolated SKTM mini-grid", "mini-réseau isolé de SKTM", "شبكة معزولة تابعة لشركة SKTM"),
}

ZONE_LABELS: dict[str, dict[str, str]] = {
    "coastal_tell": _f("Coastal Tell", "Tell côtier", "التل الساحلي"),
    "high_plateaus": _f("High Plateaus (steppe)", "Hauts Plateaux (steppe)", "الهضاب العليا (السهوب)"),
    "saharan_oasis": _f("Saharan oasis", "Oasis saharienne", "واحة صحراوية"),
    "deep_sahara": _f("Deep Sahara", "Grand Sahara", "الصحراء الكبرى"),
}


# ---------------------------------------------------------------------------
# Geodesy helpers
# ---------------------------------------------------------------------------
def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in kilometres."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(min(1.0, a)))


def distance_to_polyline_km(lat: float, lon: float, line: tuple[tuple[float, float], ...]) -> float:
    """Exact point-to-segment distance on a local equirectangular projection (error < 0.5 % at this scale)."""
    k_lat = math.pi * EARTH_RADIUS_KM / 180.0
    best = float("inf")
    for (la1, lo1), (la2, lo2) in zip(line, line[1:]):
        k_lon = k_lat * math.cos(math.radians((la1 + la2 + 2 * lat) / 4))
        ax, ay = (lo1 - lon) * k_lon, (la1 - lat) * k_lat
        bx, by = (lo2 - lon) * k_lon, (la2 - lat) * k_lat
        dx, dy = bx - ax, by - ay
        seg2 = dx * dx + dy * dy
        t = 0.0 if seg2 == 0 else max(0.0, min(1.0, -(ax * dx + ay * dy) / seg2))
        px, py = ax + t * dx, ay + t * dy
        best = min(best, math.hypot(px, py))
    return best


@lru_cache(maxsize=4096)
def coast_distance_km(lat: float, lon: float) -> float:
    """Distance to the Mediterranean coastline (0 for points on/over the sea north of the coast)."""
    return distance_to_polyline_km(lat, lon, COASTLINE)


@lru_cache(maxsize=4096)
def nearest_export_hub(lat: float, lon: float) -> tuple[str, float]:
    name, (h_lat, h_lon) = min(EXPORT_HUBS.items(), key=lambda kv: haversine_km(lat, lon, *kv[1]))
    return name, haversine_km(lat, lon, h_lat, h_lon)


@lru_cache(maxsize=4096)
def south2_distance_km(lat: float, lon: float) -> float:
    return distance_to_polyline_km(lat, lon, SOUTH2_CORRIDOR)


@lru_cache(maxsize=4096)
def barrage_vert_distance_km(lat: float, lon: float) -> float:
    return distance_to_polyline_km(lat, lon, BARRAGE_VERT_AXIS)


@lru_cache(maxsize=4096)
def nearest_wilaya(lat: float, lon: float) -> tuple[Wilaya, float]:
    """Nearest wilaya seat by Haversine distance (pure offline lookup, always succeeds)."""
    best = min(WILAYAS, key=lambda w: haversine_km(lat, lon, *w.centroid))
    return best, haversine_km(lat, lon, *best.centroid)


def get_wilaya(code_or_name: str) -> Wilaya:
    """Look a wilaya up by code (``"1"``, ``"01"``) or by EN/FR/AR name (accent/case-insensitive)."""
    key = str(code_or_name).strip()
    if key.isdigit():
        code = key.zfill(2)
        if code in WILAYAS_BY_CODE:
            return WILAYAS_BY_CODE[code]
    folded = _fold(key)
    for w in WILAYAS:
        if folded in (_fold(w.name_en), _fold(w.name_fr), _fold(w.name_ar)):
            return w
    raise KeyError(f"Unknown wilaya: {code_or_name!r}")


def _fold(text: str) -> str:
    import unicodedata

    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return "".join(c for c in text.lower() if c.isalnum())


# ---------------------------------------------------------------------------
# Representative climate profiles (used by the portfolio optimiser and as long-term priors)
# ---------------------------------------------------------------------------
_HUMIDITY = {"coastal_tell": 68.0, "high_plateaus": 52.0, "saharan_oasis": 36.0, "deep_sahara": 22.0}
_SUMMER_MINUS_ANNUAL_TMAX = {"coastal_tell": 9.5, "high_plateaus": 13.0, "saharan_oasis": 12.5, "deep_sahara": 11.5}
_DIURNAL_RANGE = {"coastal_tell": 9.0, "high_plateaus": 12.5, "saharan_oasis": 13.5, "deep_sahara": 14.5}
_SUMMER_RH_FACTOR = {"coastal_tell": 0.85, "high_plateaus": 0.60, "saharan_oasis": 0.60, "deep_sahara": 0.70}


def representative_telemetry(code: str, season: Literal["annual", "summer"] = "annual") -> dict[str, float]:
    """Daily-mean telemetry dictionary (``windowDays = 1``) describing a wilaya's typical climate.

    ``annual`` is the long-term average day; ``summer`` is a typical June–August day, which is the
    relevant season for wildfire and heat-stress planning.
    """
    w = WILAYAS_BY_CODE[code]
    zone = w.climate_zone
    humidity = _HUMIDITY[zone]
    if zone == "coastal_tell" and coast_distance_km(*w.centroid) > 45:
        humidity -= 8.0  # interior Tell basins are markedly drier than the littoral
    soil = 0.03 + 0.25 * min(1.0, w.precip_annual_mm / 900.0)
    tmax_annual = w.tmax_summer_c - _SUMMER_MINUS_ANNUAL_TMAX[zone]
    if season == "summer":
        tmax = w.tmax_summer_c
        littoral = zone == "coastal_tell" and coast_distance_km(*w.centroid) <= 45
        rh_factor = 0.80 if littoral else (0.65 if zone == "coastal_tell" else _SUMMER_RH_FACTOR[zone])
        return {
            "lat": w.lat, "lon": w.lon,
            "tempMaxC": tmax,
            "tempMinC": tmax - _DIURNAL_RANGE[zone],
            "solarRadiationMj": min(30.0, w.ghi_annual_mj * 1.32),
            "windSpeed100mKmh": w.wind100_annual_kmh,
            "humidityPct": humidity * rh_factor,
            "precipitationMm": w.precip_annual_mm * 0.04 / 92.0,
            "et0EvapotranspirationMm": w.et0_annual_mm * 0.42 / 92.0,
            "soilMoisture": soil * 0.55,
            "windowDays": 1,
            "elevationM": w.elevation_m,
        }
    return {
        "lat": w.lat, "lon": w.lon,
        "tempMaxC": tmax_annual,
        "tempMinC": tmax_annual - _DIURNAL_RANGE[zone],
        "solarRadiationMj": w.ghi_annual_mj,
        "windSpeed100mKmh": w.wind100_annual_kmh,
        "humidityPct": humidity,
        "precipitationMm": w.precip_annual_mm / 365.0,
        "et0EvapotranspirationMm": w.et0_annual_mm / 365.0,
        "soilMoisture": soil,
        "windowDays": 1,
        "elevationM": w.elevation_m,
    }


assert len(WILAYAS) == 58 and [w.code for w in WILAYAS] == [f"{i:02d}" for i in range(1, 59)], "wilaya table must hold codes 01–58"
