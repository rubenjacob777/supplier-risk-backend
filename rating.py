# Weights of the three parts (they are rescaled if a part has no data yet)
DELIVERY_WEIGHT = 50
QUALITY_WEIGHT = 30
COMMUNICATION_WEIGHT = 20

# Inside the delivery part
ON_TIME_SHARE = 0.7       # 70% on-time rate, 30% lateness severity
MAX_DELAY_DAYS = 10       # average delay at which severity points hit 0

MIN_ORDERS_FOR_CONFIDENCE = 3
MIN_REVIEWS_FOR_CONFIDENCE = 3


def grade_for(score):
    if score >= 85: return "A"
    if score >= 70: return "B"
    if score >= 55: return "C"
    if score >= 40: return "D"
    return "F"


def risk_for(score):
    if score >= 70: return "Low"
    if score >= 50: return "Medium"
    return "High"


def calculate_rating(delivered, late, avg_delay, review_count=0,
                     avg_quality=None, avg_communication=None):
    """Returns None if there is no data at all."""
    parts = {}  # key -> (value 0-100, weight)
    details = {}

    if delivered:
        on_time_rate = (delivered - late) / delivered
        severity = 1 - min(avg_delay / MAX_DELAY_DAYS, 1)
        parts["delivery"] = (100 * (ON_TIME_SHARE * on_time_rate + (1 - ON_TIME_SHARE) * severity),
                             DELIVERY_WEIGHT)
        details["delivery"] = f"{round(on_time_rate * 100)}% on time, avg delay {round(avg_delay, 1)} days"

    if review_count:
        q = float(avg_quality)
        c = float(avg_communication)
        parts["quality"] = (q / 10 * 100, QUALITY_WEIGHT)
        parts["communication"] = (c / 5 * 100, COMMUNICATION_WEIGHT)
        details["quality"] = f"avg {round(q, 1)} / 10"
        details["communication"] = f"avg {round(c, 1)} / 5"

    if not parts:
        return None

    total_weight = sum(w for _, w in parts.values())
    score = round(sum(v * w for v, w in parts.values()) / total_weight, 1)

    labels = {
        "delivery": "Delivery performance",
        "quality": "Material quality",
        "communication": "Communication & service",
    }
    components = []
    for key in ("delivery", "quality", "communication"):
        if key in parts:
            value, weight = parts[key]
            components.append({
                "key": key, "label": labels[key], "available": True,
                "detail": details[key],
                "points": round(value * weight / total_weight, 1),
                "max_points": round(weight / total_weight * 100, 1),
            })
        else:
            components.append({
                "key": key, "label": labels[key], "available": False,
                "detail": "no data yet", "points": 0, "max_points": 0,
            })

    limited = ("delivery" in parts and delivered < MIN_ORDERS_FOR_CONFIDENCE) or \
              ("quality" in parts and review_count < MIN_REVIEWS_FOR_CONFIDENCE)

    return {
        "score": score,
        "stars": round(score / 10) / 2,
        "grade": grade_for(score),
        "risk_level": risk_for(score),
        "components": components,
        "complete": len(parts) == 3,
        "limited_data": limited,
    }
