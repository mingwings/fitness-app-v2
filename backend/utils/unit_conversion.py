from __future__ import annotations

KG_TO_LBS = 2.20462
CM_TO_INCHES = 0.393701
INCHES_PER_FOOT = 12


def kg_to_lbs(kg: float) -> float:
    return round(kg * KG_TO_LBS, 1)


def lbs_to_kg(lbs: float) -> float:
    return round(lbs / KG_TO_LBS, 1)


def cm_to_feet_inches(cm: float) -> str:
    total_inches = cm * CM_TO_INCHES
    feet = int(total_inches // INCHES_PER_FOOT)
    inches = round(total_inches % INCHES_PER_FOOT, 1)
    return f"{feet}'{inches}\""


def feet_inches_to_cm(feet: int, inches: float) -> float:
    total_inches = (feet * INCHES_PER_FOOT) + inches
    return round(total_inches / CM_TO_INCHES, 1)
