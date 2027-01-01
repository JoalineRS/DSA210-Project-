"""Transparent surface-form coding. Labels denote explicit word matches, not inferred sentiment."""
import re
import unicodedata
from functools import lru_cache

def normalize(text):
    text = unicodedata.normalize("NFKD", text.lower().replace("ı","i"))
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", text).strip()

# Patterns operate on both spaced text and hashtags with no spaces.
# Avoid isolated 'kur', 'iş', 'oy', 'zam' substrings: they have many false matches.
RULES = {
    "Prices": [
        r"enflasyon", r"hayatpahal", r"pahalilik", r"alimgucu", r"gecimsikint",
        r"fahisfiyat", r"fiyatart", r"fiyatlar", r"tuketici fiyat", r"tufe", r"tufe", 
        r"\bzam\b", r"\bzamlar\b", r"\bzamli\b", r"zamgeldi", r"zammi", r"zamlarageri",
        r"gida fiyat", r"market fiyat", r"ekmekfiyat", r"ekmekzam", r"benzinzam", r"motorinzam",
        r"akaryakitzam", r"elektrikzam", r"dogalgazzam", r"sekerzam", r"cayzam",
    ],
    "Income/employment": [
        r"asgariucret", r"memurmaas", r"emeklimaas", r"maaszam", r"\bmaas\b", r"\bmaaslar\b",
        r"\bissizlik\b", r"\bistihdam\b", r"gecinen", r"memura\d+bin", r"emekliye\d+bin",
        r"emeklizamm", r"memurzamm", r"\beyt\b", r"emekliikramiye", r"\bkadro\b", r"taseronkadro",
        r"ogretmenatama", r"isci ucret", r"isciucret",
    ],
    "Currency": [
        r"\bdolar\b", r"\bdolar[0-9]+\b", r"dolarkuru", r"\beuro\b", r"\bdoviz\b",
        r"turklirasi", r"dovizkuru", r"\bkurkorumali\b", r"\bmerkezbankasi\b",
    ],
    "Housing": [
        r"\bkira\b", r"\bkiralar\b", r"kirazam", r"kirafiyat", r"kiraci", r"evsahibi",
        r"konutfiyat", r"konutkira", r"kiralik ev", r"kiralikev", r"barinamiyoruz",
    ],
    "Education": [
        r"\buniversite\b", r"universiteogrenci", r"\bkyk\b", r"kykburs", r"kykyurt",
        r"\byks\b", r"\blys\b", r"\btyt\b", r"\bayt\b", r"ogrenciburs", r"bursucret",
        r"\byurtlar\b", r"\bogrenciler\b", r"\bogrenci\b", r"egitimucret", r"okulharc",
    ],
    "Election": [
        r"\bsecim\b", r"secim2023", r"secimsonuc", r"secimlere", r"secime", r"\bsandik\b",
        r"sandiklar", r"oyver", r"\boylar\b", r"\boylama\b", r"\bys[k]\b", r"cumhurbaskanligi secim",
    ]
}
ECONOMIC = ("Prices", "Income/employment", "Currency", "Housing")
RULES = {k: tuple(dict.fromkeys(v)) for k,v in RULES.items()}
COMPILED = {k:[re.compile(p) for p in v] for k,v in RULES.items()}

# Explicit exclusions identified by reviewing high-frequency matched names.
# They are excluded from the relevant label, not from the denominator.
EXCLUSIONS = {
    "Housing": (r"kusursuzkiraci", r"kiracoin"),
    "Currency": (r"euro2024", r"euro2020", r"euroleague", r"eurovision"),
    "Prices": (r"ttverilir", r"ttyapilir", r"tthizmeti", r"uygu+n?fiyat", r"ucuzfiyat"),
}
STRICT_PATTERNS = [re.compile(p) for p in [
    r"enflasyon", r"hayatpahal", r"pahalilik", r"alimgucu", r"gecimsikint",
    r"fahisfiyat", r"fiyatart", r"tuketici fiyat", r"tufe",
    r"gida fiyat", r"market fiyat", r"ekmekfiyat", r"ekmekzam", r"benzinzam",
    r"motorinzam", r"akaryakitzam", r"elektrikzam", r"dogalgazzam",
]]

@lru_cache(maxsize=200000)
def classify(text):
    s=normalize(text); compact=s.replace(" ","")
    labels=[]
    for k, patterns in COMPILED.items():
        if any(p.search(s) or p.search(compact) for p in patterns):
            if not any(re.search(p,compact) for p in EXCLUSIONS.get(k,())):
                labels.append(k)
    return tuple(labels)

@lru_cache(maxsize=200000)
def strict_price(text):
    s=normalize(text); compact=s.replace(" ","")
    return "Prices" in classify(text) and any(p.search(s) or p.search(compact) for p in STRICT_PATTERNS)
