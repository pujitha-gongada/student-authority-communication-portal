def generate_ai_summary(text_list):
    """
    Summarizes a list of complaint descriptions by categorizing and counting them.
    This provides a proper overview instead of just repeating the first few sentences.
    """
    if not text_list or len(text_list) == 0:
        return "No complaints available for summary."

    total_count = len(text_list)
    
    # Simple keyword-based categorization for the summary
    categories = {
        "Academic": ["exam", "class", "subject", "teacher", "faculty", "marks", "academic"],
        "Infrastructure": ["water", "light", "fan", "bench", "room", "washroom", "toilet", "biometric"],
        "Sports": ["sports", "game", "ground", "cricket", "football", "pt"],
        "Placements": ["placement", "job", "interview", "company", "training"]
    }
    
    found_categories = {}
    for text in text_list:
        matched = False
        for cat, keywords in categories.items():
            if any(kw in text.lower() for kw in keywords):
                found_categories[cat] = found_categories.get(cat, 0) + 1
                matched = True
                break
        if not matched:
            found_categories["General"] = found_categories.get("General", 0) + 1

    # Build the summary string
    summary = f"Currently, there are {total_count} complaints in the system. "
    
    cat_details = []
    for cat, count in found_categories.items():
        cat_details.append(f"{count} related to {cat}")
    
    summary += "Summary of issues: " + ", ".join(cat_details) + ". "
    summary += "Urgent attention is recommended for unresolved matters to improve student satisfaction."

    return summary