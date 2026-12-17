"""Pesticides an advisor must check before repeating an old answer.

STATUS comes from the official "List of pesticides which are banned, refused registration
and restricted in use" (Directorate of Plant Protection, Quarantine & Storage, updated
31.03.2024): https://ppqs.gov.in/sites/default/files/list_of_pesticides_which_are_banned_refused_registration_and_restricted_in_use_0.pdf
Molecules not on that list (paraquat, glyphosate) are only flagged "check registration".
Rules change after that date, so every flag still asks the advisor to confirm (CIB&RC).
Names are matched in English and in the Indian scripts of the archive, using spellings
found in the records.
"""

import re

# One entry per molecule: English forms first, then Indian-script stems (no word boundaries,
# because Indian-script words often carry attached case endings).
MOLECULES = {
    "chlorpyrifos": r"chlorpyri?ph?os|chlorpyrifos|chloropyriphos|chlorophyriphos|dursban|"
                    r"क्लोरपाय|क्लोरोपाय|ક્લોરપાય|ક્લોરોપાય|ક્લોરોપાઈ|ਕਲੋਰਪਾਈ|குளோர்பைரி|క్లోరిపైరి|క్లోర్పైరి|ক্লোরপাইরি",
    "methoxy ethyl mercury chloride (MEMC)": r"methoxy ?ethyl ?mercury|\bmemc\b|emisan|एमिसान|इमिसान",
    "trifluralin": r"trifluralin|treflan|ट्राइफ्लुरालिन",
    "trichlorfon": r"trichlorfon|dipterex",
    "linuron": r"linuron|afalon",
    "BHC": r"\bBHC\b|benzene hexachloride|\bHCH\b|बीएचसी|बी\.एच\.सी",
    "methomyl": r"methomyl|lannate|मेथोमिल|मिथोमिल|મેથોમાઈલ|మిథోమిల్",
    "alachlor": r"alachlor|\blasso\b|एलाक्लोर|ऐलाक्लोर|अलाक्लोर",
    "diazinon": r"diazinon|डायजिनॉन|डाइजिनॉन",
    "fenthion": r"fenthion|lebaycid|फेंथियान|फेन्थियान",
    "thiometon": r"thiometon|ekatin",
    "tridemorph": r"tridemorph|calixin|कैलिक्सिन",
    "dinocap": r"dinocap|karathane|कैराथेन",
    "fenarimol": r"fenarimol",
    "monocrotophos": r"monocrotophos|monocrotofos|monocrotophas|मोनोक्रोटोफ|મોનોક્રોટોફ|ਮੋਨੋਕਰੋਟੋਫ|மோனோகுரோட|மோனோக்ரோட|మొనోక్రోటో|మోనోక్రోటో|మోనొక్రోటో|মনোক্রোটো|nuvacron|नुवाक्रॉन|नुवाक्रान",
    "phorate": r"phorate|phoret|thimet|फोरेट|ફોરેટ|ਫੋਰੇਟ|போரேட்|ఫోరేట్|ফোরেট|थ[िी]मेट|थायमेट|ਥਿਮੇਟ|થીમેટ",
    "carbofuran": r"carbofuran|furadan|கார்போப்யுரான்|கார்போபியூரான்|कार्बोफ्यूरान|कार्बोफ्युरान|कार्बोफुरान|કર્બોફ્યુરાન|કાર્બોફ્યુરાન|ਕਾਰਬੋਫੂਰਾਨ|ਕਾਰਬੋਫਿਊਰਾਨ|கார்போபியூரான்|கார்போஃபியூரான்|కార్బోఫ్యూరాన్|কার্বোফুরান",
    "dichlorvos (DDVP)": r"dichlorvos|ddvp|nuvan|डीडीवीपी|डाइक्लोरवास|डाईक्लोरवास|ડીડીવીપી|ડાયક્લોરવોસ|டைகுளோர்வ|డైక్లోర్వా|नुवान|नुव्हान|ਨੁਵਾਨ|નુવાન|నువాన్|डा[इईय]क्लोर(?:वो|वा|व्ह)|ਡੈਕਲੋਰਵਾ",
    "carbaryl": r"carbaryl|sevin|ਸੇਵਿਨ|ਕਾਰਬਾਰੀਲ|ਕਾਰਬਰਿਲ|कार्बेरिल|कार्बारिल|કાર્બારીલ|કાર્બારિલ|కార్బరి?ల్",
    "phosphamidon": r"phosphamidon|फॉस्फामिडॉन|फास्फामिडान|फॉस्फामिडान|ફોસ્ફામિડોન|ਫੋਸਫੋਮਿਡੋਨ",
    "triazophos": r"tr[iy]?[iy]?azoph?os|trizophos|hostathion|ट्रा[यइई]?[जझ]ो|ट्रा[यइई]?[जझ]ोफ|ટ્રા[યઇઈ]?[જઝ]ોફ|ਟ੍?ਰਾ[ਇਈ]ਜ਼?ੋਫ|ట్ర[ైయా]+జోఫ|டிரை?ய?சோபா|ட்ரைஅசோபா",
    "aluminium phosphide": r"alumin(?:i)?um phosphide|celphos|sulphas|सल्फास|सेल्फास|फास्फाइड|फॉस्फाइड|ફોસ્ફાઈડ|ફોસ્ફાઇડ|સેલ્ફોસ|ਫਾਸਫਾਈਡ|ਸੈਲਫਾਸ|செல்பாஸ்|பாஸ்பைடு|ফসফাইড",
    "endosulfan": r"endosulfan|एंडोसल्फान|एण्डोसल्फान|એન્ડોસલ્ફાન",
    "methyl parathion": r"methyl parathion|parathion|folidol|metacid|फॉलिडोल|फोलिडोल|पैराथियान|पैराथियॉन|પેરાથીઓન",
    "benomyl": r"benomyl|बेनोमिल",
    "dicofol": r"dicofol|डाइकोफॉल",
    "paraquat": r"paraquat|gramoxone|पैराक्वाट|ग्रामोक्सोन|పారాక్వా|గ్రామోక్సో|પેરાક્વા|பாராகுவா|पॅराक्व",
    "glyphosate": r"glyphosate|round ?up|ग्लाइफोसेट|ग्लायफोसेट|ગ્લાયફોસેટ|గ్లైఫో|கிளைபோச|ग्लाइफोसे",
}
_PATTERNS = {name: re.compile(p, re.IGNORECASE) for name, p in MOLECULES.items()}


_BANNED = {"alachlor", "benomyl", "carbaryl", "diazinon", "dichlorvos (DDVP)", "dicofol", "dinocap",
           "endosulfan", "fenarimol", "methoxy ethyl mercury chloride (MEMC)", "trichlorfon", "linuron", "BHC", "fenthion", "methomyl", "methyl parathion", "phorate",
           "phosphamidon", "thiometon", "triazophos", "tridemorph"}
_RESTRICTED = {"aluminium phosphide": "use only by approved operators, except small tablets",
               "carbofuran": "only the 3% encapsulated granule (CG) remains",
               "chlorpyrifos": "not allowed on ber, citrus or tobacco",
               "trifluralin": "allowed on wheat only",
               "monocrotophos": "banned on vegetables; 36% SL being discontinued"}


def status(name: str) -> str:
    """Official status on the 31.03.2024 PPQS list: 'banned', 'restricted: ...' or 'check'."""
    if name in _BANNED:
        return "banned"
    if name in _RESTRICTED:
        return "restricted: " + _RESTRICTED[name]
    return "check"


def pesticides_to_check(text: str) -> list[str]:
    """Names of listed molecules that the text mentions, in any covered script."""
    return [name for name, p in _PATTERNS.items() if p.search(text)]
