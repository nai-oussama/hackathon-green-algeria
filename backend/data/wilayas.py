"""Reference table of Algeria's 69 wilayas (Loi 26-06 of 4 April 2026, JO n°25; codes 59-69 per decree 26-206).

Each entry carries the official code (01-69), English / French / Arabic names,
an approximate centroid ``[lat, lon]`` (wilaya seat) and the eco-climatic zone
used by the Geo-AI scoring engine:

* ``coastal_tell``   - Mediterranean Tell: coast, Tell Atlas, forest belt, plains
* ``high_plateaus``  - Steppe / Hauts Plateaux, Barrage Vert belt, chotts
* ``saharan_oasis``  - Pre-Saharan & northern Saharan oases (Ziban, M'zab, Souf, Saoura...)
* ``deep_sahara``    - Central & southern Sahara (Touat, Tidikelt, Hoggar, Tassili...)
"""

from __future__ import annotations

import math
import re
import unicodedata
from dataclasses import dataclass
from typing import Literal

EcoZone = Literal["coastal_tell", "high_plateaus", "saharan_oasis", "deep_sahara"]


@dataclass(frozen=True, slots=True)
class Wilaya:
    code: str
    name_en: str
    name_fr: str
    name_ar: str
    centroid: tuple[float, float]
    zone: EcoZone

    def name(self, lang: str) -> str:
        return {"fr": self.name_fr, "ar": self.name_ar}.get(lang, self.name_en)


# fmt: off
WILAYAS: tuple[Wilaya, ...] = (
    Wilaya("01", "Adrar", "Adrar", "أدرار", (27.8743, -0.2939), "deep_sahara"),
    Wilaya("02", "Chlef", "Chlef", "الشلف", (36.1650, 1.3345), "coastal_tell"),
    Wilaya("03", "Laghouat", "Laghouat", "الأغواط", (33.8000, 2.8650), "high_plateaus"),
    Wilaya("04", "Oum El Bouaghi", "Oum El Bouaghi", "أم البواقي", (35.8775, 7.1135), "high_plateaus"),
    Wilaya("05", "Batna", "Batna", "باتنة", (35.5560, 6.1741), "high_plateaus"),
    Wilaya("06", "Bejaia", "Béjaïa", "بجاية", (36.7509, 5.0567), "coastal_tell"),
    Wilaya("07", "Biskra", "Biskra", "بسكرة", (34.8504, 5.7280), "saharan_oasis"),
    Wilaya("08", "Bechar", "Béchar", "بشار", (31.6177, -2.2154), "saharan_oasis"),
    Wilaya("09", "Blida", "Blida", "البليدة", (36.4700, 2.8300), "coastal_tell"),
    Wilaya("10", "Bouira", "Bouira", "البويرة", (36.3750, 3.9000), "coastal_tell"),
    Wilaya("11", "Tamanrasset", "Tamanrasset", "تمنراست", (22.7850, 5.5228), "deep_sahara"),
    Wilaya("12", "Tebessa", "Tébessa", "تبسة", (35.4042, 8.1242), "high_plateaus"),
    Wilaya("13", "Tlemcen", "Tlemcen", "تلمسان", (34.8783, -1.3150), "coastal_tell"),
    Wilaya("14", "Tiaret", "Tiaret", "تيارت", (35.3711, 1.3170), "high_plateaus"),
    Wilaya("15", "Tizi Ouzou", "Tizi Ouzou", "تيزي وزو", (36.7118, 4.0459), "coastal_tell"),
    Wilaya("16", "Algiers", "Alger", "الجزائر", (36.7538, 3.0588), "coastal_tell"),
    Wilaya("17", "Djelfa", "Djelfa", "الجلفة", (34.6729, 3.2630), "high_plateaus"),
    Wilaya("18", "Jijel", "Jijel", "جيجل", (36.8200, 5.7667), "coastal_tell"),
    Wilaya("19", "Setif", "Sétif", "سطيف", (36.1898, 5.4108), "high_plateaus"),
    Wilaya("20", "Saida", "Saïda", "سعيدة", (34.8303, 0.1517), "high_plateaus"),
    Wilaya("21", "Skikda", "Skikda", "سكيكدة", (36.8762, 6.9092), "coastal_tell"),
    Wilaya("22", "Sidi Bel Abbes", "Sidi Bel Abbès", "سيدي بلعباس", (35.1899, -0.6309), "coastal_tell"),
    Wilaya("23", "Annaba", "Annaba", "عنابة", (36.9000, 7.7667), "coastal_tell"),
    Wilaya("24", "Guelma", "Guelma", "قالمة", (36.4621, 7.4261), "coastal_tell"),
    Wilaya("25", "Constantine", "Constantine", "قسنطينة", (36.3650, 6.6147), "coastal_tell"),
    Wilaya("26", "Medea", "Médéa", "المدية", (36.2642, 2.7539), "coastal_tell"),
    Wilaya("27", "Mostaganem", "Mostaganem", "مستغانم", (35.9312, 0.0891), "coastal_tell"),
    Wilaya("28", "M'Sila", "M'Sila", "المسيلة", (35.7058, 4.5419), "high_plateaus"),
    Wilaya("29", "Mascara", "Mascara", "معسكر", (35.3967, 0.1400), "coastal_tell"),
    Wilaya("30", "Ouargla", "Ouargla", "ورقلة", (31.9493, 5.3250), "saharan_oasis"),
    Wilaya("31", "Oran", "Oran", "وهران", (35.6971, -0.6308), "coastal_tell"),
    Wilaya("32", "El Bayadh", "El Bayadh", "البيض", (33.6831, 1.0192), "high_plateaus"),
    Wilaya("33", "Illizi", "Illizi", "إليزي", (26.4833, 8.4667), "deep_sahara"),
    Wilaya("34", "Bordj Bou Arreridj", "Bordj Bou Arréridj", "برج بوعريريج", (36.0731, 4.7611), "high_plateaus"),
    Wilaya("35", "Boumerdes", "Boumerdès", "بومرداس", (36.7664, 3.4772), "coastal_tell"),
    Wilaya("36", "El Tarf", "El Tarf", "الطارف", (36.7672, 8.3138), "coastal_tell"),
    Wilaya("37", "Tindouf", "Tindouf", "تندوف", (27.6711, -8.1474), "deep_sahara"),
    Wilaya("38", "Tissemsilt", "Tissemsilt", "تيسمسيلت", (35.6072, 1.8109), "high_plateaus"),
    Wilaya("39", "El Oued", "El Oued", "الوادي", (33.3683, 6.8674), "saharan_oasis"),
    Wilaya("40", "Khenchela", "Khenchela", "خنشلة", (35.4358, 7.1433), "high_plateaus"),
    Wilaya("41", "Souk Ahras", "Souk Ahras", "سوق أهراس", (36.2864, 7.9511), "coastal_tell"),
    Wilaya("42", "Tipaza", "Tipaza", "تيبازة", (36.5894, 2.4475), "coastal_tell"),
    Wilaya("43", "Mila", "Mila", "ميلة", (36.4503, 6.2644), "coastal_tell"),
    Wilaya("44", "Ain Defla", "Aïn Defla", "عين الدفلى", (36.2639, 1.9679), "coastal_tell"),
    Wilaya("45", "Naama", "Naâma", "النعامة", (33.2667, -0.3167), "high_plateaus"),
    Wilaya("46", "Ain Temouchent", "Aïn Témouchent", "عين تموشنت", (35.2971, -1.1400), "coastal_tell"),
    Wilaya("47", "Ghardaia", "Ghardaïa", "غرداية", (32.4909, 3.6735), "saharan_oasis"),
    Wilaya("48", "Relizane", "Relizane", "غليزان", (35.7373, 0.5559), "coastal_tell"),
    Wilaya("49", "Timimoun", "Timimoun", "تيميمون", (29.2639, 0.2310), "saharan_oasis"),
    Wilaya("50", "Bordj Badji Mokhtar", "Bordj Badji Mokhtar", "برج باجي مختار", (21.3280, 0.9480), "deep_sahara"),
    Wilaya("51", "Ouled Djellal", "Ouled Djellal", "أولاد جلال", (34.4200, 5.0700), "saharan_oasis"),
    Wilaya("52", "Beni Abbes", "Béni Abbès", "بني عباس", (30.1300, -2.1700), "saharan_oasis"),
    Wilaya("53", "In Salah", "In Salah", "عين صالح", (27.1970, 2.4830), "deep_sahara"),
    Wilaya("54", "In Guezzam", "In Guezzam", "عين قزام", (19.5670, 5.7670), "deep_sahara"),
    Wilaya("55", "Touggourt", "Touggourt", "تقرت", (33.1050, 6.0600), "saharan_oasis"),
    Wilaya("56", "Djanet", "Djanet", "جانت", (24.5540, 9.4850), "deep_sahara"),
    Wilaya("57", "El M'Ghair", "El M'Ghair", "المغير", (33.9500, 5.9200), "saharan_oasis"),
    Wilaya("58", "El Meniaa", "El Meniaa", "المنيعة", (30.5800, 2.8800), "saharan_oasis"),
    # 2026 division: 11 wilayas carved out of Laghouat, Batna, Biskra, Tebessa, Tlemcen, Tiaret,
    # Djelfa, Medea, M'Sila and El Bayadh. Centroid = wilaya seat.
    Wilaya("59", "Aflou", "Aflou", "أفلو", (34.1100, 2.1000), "high_plateaus"),
    Wilaya("60", "Barika", "Barika", "بريكة", (35.3890, 5.3650), "high_plateaus"),
    Wilaya("61", "El Kantara", "El Kantara", "القنطرة", (35.2200, 5.7100), "saharan_oasis"),
    Wilaya("62", "Bir El Ater", "Bir El Ater", "بئر العاتر", (34.7440, 8.0600), "high_plateaus"),
    Wilaya("63", "El Aricha", "El Aricha", "العريشة", (34.2230, -1.2650), "high_plateaus"),
    Wilaya("64", "Ksar Chellala", "Ksar Chellala", "قصر الشلالة", (35.2130, 2.3170), "high_plateaus"),
    Wilaya("65", "Ain Oussera", "Aïn Oussera", "عين وسارة", (35.4510, 2.9060), "high_plateaus"),
    Wilaya("66", "Messaad", "Messaâd", "مسعد", (34.1540, 3.4990), "saharan_oasis"),
    Wilaya("67", "Ksar El Boukhari", "Ksar El Boukhari", "قصر البخاري", (35.8890, 2.7480), "high_plateaus"),
    Wilaya("68", "Bou Saada", "Bou Saâda", "بوسعادة", (35.2130, 4.1810), "saharan_oasis"),
    Wilaya("69", "El Abiodh Sidi Cheikh", "El Abiodh Sidi Cheikh", "الأبيض سيدي الشيخ", (32.8960, 0.5450), "saharan_oasis"),
)
# fmt: on

WILAYAS_BY_CODE: dict[str, Wilaya] = {w.code: w for w in WILAYAS}

# Thematic groupings used by the recommendation engine.
FOREST_WILAYAS = frozenset({"06", "10", "15", "18", "21", "24", "36", "41", "43"})  # Kabylie, Babors, Numidian cork-oak belt
URBAN_WILAYAS = frozenset({"09", "16", "23", "25", "31"})  # dense metropolitan wilayas
SEA_COAST_WILAYAS = frozenset({"02", "06", "13", "15", "16", "18", "21", "23", "27", "31", "35", "36", "42", "46"})
# High-wind corridors from the CDER / ONM national wind atlas (Adrar-Kabertene, Tindouf, In Salah, steppe).
WIND_CORRIDOR_WILAYAS = frozenset({"01", "37", "53", "49", "17", "14", "32", "45", "03", "08", "52", "59", "64", "65", "69"})

ZONE_LABELS: dict[str, dict[str, str]] = {
    "coastal_tell": {"en": "Coastal Tell", "fr": "Tell côtier", "ar": "التل الساحلي"},
    "high_plateaus": {"en": "High Plateaus (steppe)", "fr": "Hauts Plateaux (steppe)", "ar": "الهضاب العليا (السهوب)"},
    "saharan_oasis": {"en": "Saharan oasis", "fr": "Oasis saharienne", "ar": "واحة صحراوية"},
    "deep_sahara": {"en": "Deep Sahara", "fr": "Grand Sahara", "ar": "الصحراء الكبرى"},
}

EARTH_RADIUS_KM = 6371.0088


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in kilometres."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(min(1.0, a)))


def nearest_wilaya(lat: float, lon: float) -> tuple[Wilaya, float]:
    """Nearest wilaya seat by Haversine distance. Always succeeds (pure offline lookup)."""
    best = min(WILAYAS, key=lambda w: haversine_km(lat, lon, *w.centroid))
    return best, haversine_km(lat, lon, *best.centroid)


_PREFIXES = re.compile(r"^(wilaya( de| d')?|province( de| d')?|ولاية)\s*", re.IGNORECASE)
_SUFFIXES = re.compile(r"\s*(province|wilaya)$", re.IGNORECASE)


def _normalize(text: str) -> str:
    text = _SUFFIXES.sub("", _PREFIXES.sub("", text.strip()))
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ة", "ه")
    return re.sub(r"[\W_]+", "", text.lower())


_NAME_INDEX: dict[str, Wilaya] = {}
for _w in WILAYAS:
    for _n in (_w.name_en, _w.name_fr, _w.name_ar):
        _NAME_INDEX[_normalize(_n)] = _w
# Common OSM spellings that differ from the official romanisation.
for _alias, _code in {"alger": "16", "algiers": "16", "eltaref": "36", "msila": "28", "elmghair": "57", "elmeghaier": "57",
                      "bordjbouarreridj": "34", "ainsalah": "53", "inamenas": "33", "elmenia": "58",
                      "ainoussara": "65", "messad": "66", "bousaada": "68", "ksarchellala": "64", "elbayadh": "32"}.items():
    _NAME_INDEX[_alias] = WILAYAS_BY_CODE[_code]


def match_wilaya_name(name: str | None) -> Wilaya | None:
    """Map a free-text state/province name (e.g. from Nominatim, any language) to a wilaya."""
    if not name:
        return None
    return _NAME_INDEX.get(_normalize(name))
