ON_TIME_WEIGHT = 70
SEVERITY_WEIGHT = 30
MAX_DELAY_DAYS = 10      # average delay at which severity points hit 0
MIN_ORDERS_FOR_CONFIDENCE = 3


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


def calculate_rating(delivered, late, avg_delay):
    """delivered = delivered orders, late = how many of those were late,
    avg_delay = average days late across delivered orders (on-time counts as 0)."""
    if not delivered:
        return None
    on_time_rate = (delivered - late) / delivered
    on_time_points = ON_TIME_WEIGHT * on_time_rate
    severity_points = SEVERITY_WEIGHT * (1 - min(avg_delay / MAX_DELAY_DAYS, 1))
    score = round(on_time_points + severity_points, 1)
    return {
        "score": score,
        "stars": round(score / 10) / 2,
        "grade": grade_for(score),
        "risk_level": risk_for(score),
        "on_time_rate": round(on_time_rate * 100),
        "on_time_points": round(on_time_points, 1),
        "severity_points": round(severity_points, 1),
        "avg_delay_days": round(avg_delay, 1),
        "limited_data": delivered < MIN_ORDERS_FOR_CONFIDENCE,
    }
