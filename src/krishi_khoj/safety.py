"""Pesticides whose registration an advisor must check before repeating an old answer.

Banned, restricted or withdrawn for some uses in India at some point; rules change, so the
app does not say which applies, only that it must be checked (CIB&RC). Names are matched in
English and in the Indian scripts of the archive, using spellings found in the records.
"""

import re

# One entry per molecule: English forms first, then Indian-script stems (no word boundaries,
# because Indian-script words often carry attached case endings).
MOLECULES = {
    "monocrotophos": r"monocrotophos|monocrotofos|monocrotophas|मोनोक्रोटोफ|મોનોક્રોટોફ|ਮੋਨੋਕਰੋਟੋਫ|மோனோகுரோட|மோனோக்ரோட|మొనోక్రోటో|మోనోక్రోటో|మోనొక్రోటో|মনোক্রোটো",
    "phorate": r"phorate|phoret|thimet|फोरेट|ફોરેટ|ਫੋਰੇਟ|போரேட்|ఫోరేట్|ফোরেট",
    "carbofuran": r"carbofuran|furadan|कार्बोफ्यूरान|कार्बोफ्युरान|कार्बोफुरान|કર્બોફ્યુરાન|કાર્બોફ્યુરાન|ਕਾਰਬੋਫੂਰਾਨ|ਕਾਰਬੋਫਿਊਰਾਨ|கார்போபியூரான்|கார்போஃபியூரான்|కార్బోఫ్యూరాన్|কার্বোফুরান",
    "dichlorvos (DDVP)": r"dichlorvos|ddvp|nuvan|डीडीवीपी|डाइक्लोरवास|डाईक्लोरवास|ડીડીવીપી|ડાયક્લોરવોસ|டைகுளோர்வ|డైక్లోర్వా",
    "carbaryl": r"carbaryl|sevin|कार्बेरिल|कार्बारिल|કાર્બારીલ|કાર્બારિલ",
    "phosphamidon": r"phosphamidon|फॉस्फामिडॉन|फास्फामिडान|फॉस्फामिडान|ફોસ્ફામિડોન|ਫੋਸਫੋਮਿਡੋਨ",
    "triazophos": r"triazophos|ट्रायजोफॉस|ट्राइजोफॉस|ट्रायझोफॉस|ट्राइजोफास|ટ્રાયજોફોસ|ટ્રાઇઝોફોસ|ਟਰਾਇਜ਼ੋਫੋਸ|ਟ੍ਰਾਈਜ਼ੋਫਾਸ|ట్రైజోఫాస్|ట్రయాజోఫాస్|டிரையசோபாஸ்",
    "aluminium phosphide": r"alumin(?:i)?um phosphide|celphos|sulphas|सल्फास|सेल्फास|फास्फाइड|फॉस्फाइड|ફોસ્ફાઈડ|ફોસ્ફાઇડ|સેલ્ફોસ|ਫਾਸਫਾਈਡ|ਸੈਲਫਾਸ|செல்பாஸ்|பாஸ்பைடு|ফসফাইড",
    "endosulfan": r"endosulfan|एंडोसल्फान|एण्डोसल्फान|એન્ડોસલ્ફાન",
    "methyl parathion": r"methyl parathion|parathion|पैराथियान|पैराथियॉन|પેરાથીઓન",
    "benomyl": r"benomyl|बेनोमिल",
    "dicofol": r"dicofol|डाइकोफॉल",
    "paraquat": r"paraquat|gramoxone|पैराक्वाट|ग्रामोक्सोन",
    "glyphosate": r"glyphosate|round ?up|ग्लाइफोसेट|ग्लायफोसेट|ગ્લાયફોસેટ",
}
_PATTERNS = {name: re.compile(p, re.IGNORECASE) for name, p in MOLECULES.items()}


def pesticides_to_check(text: str) -> list[str]:
    """Names of listed molecules that the text mentions, in any covered script."""
    return [name for name, p in _PATTERNS.items() if p.search(text)]
