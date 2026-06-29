def calculate_overall_score(
    faithfulness: float,
    relevancy: float,
    hallucination: bool
) -> float:
    
    # Hallucination detected toh score 0
    if hallucination:
        return 0.0
    
    # Weighted average
    overall = (faithfulness * 0.6) + (relevancy * 0.4)
    
    # 0-100 mein convert karo
    return round(overall * 100, 2)


def get_score_label(score: float) -> str:
    if score >= 80:
        return "Good"
    elif score >= 60:
        return "Average"
    else:
        return "Poor"