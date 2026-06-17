import re
from .shapes import ShapeId

# قوائم ثابتة للمطابخ والمكونات والتقنيات
CUISINES = {"Italian", "Sichuan", "Chinese", "Asian", "World"}
INGREDIENTS = {"ginger", "garlic", "basil", "pepper", "peppercorn"}
TECHNIQUES = {"wok", "grilling", "baking"}  # تأكد أنها lowercase

def extract_slots(question: str, shape: ShapeId) -> dict:
    """Extract slot values for the given shape from the question text."""
    slots = {}
    q = question.lower()

    # 1. استخراج المطبخ (Cuisine) — نريد أن نملأه متى ما ذُكر
    for cuisine in CUISINES:
        if re.search(rf"\b{re.escape(cuisine.lower())}\b", q):
            slots["cuisine"] = cuisine
            break

    # 2. استخراج المكون (Ingredient) - مع معالجة خاصة لـ Q14 (negation)
    if shape == ShapeId.Q14:
        parts = re.split(r"but not|without", q)
        positive_part = parts[0]
        negative_part = parts[1] if len(parts) > 1 else ""

        for ing in INGREDIENTS:
            if re.search(rf"\b{re.escape(ing.lower())}\b", positive_part):
                slots["ingredient"] = ing
                break
        for ing_neg in INGREDIENTS:
            if re.search(rf"\b{re.escape(ing_neg.lower())}\b", negative_part):
                slots["exclude_ingredient"] = ing_neg
                break
    else:
        # الحالة العامة: نبحث عن أي مكون مذكور
        for ing in INGREDIENTS:
            if re.search(rf"\b{re.escape(ing.lower())}\b", q):
                slots["ingredient"] = ing
                break

    # 3. استخراج الوقت (Q10)
    if shape == ShapeId.Q10:
        match = re.search(r"under (\d+)", q)
        if match:
            slots["max_minutes"] = int(match.group(1))

    # 4. استخراج التقنية (Q7 و Q15)
    if shape == ShapeId.Q7:
        for tech in TECHNIQUES:
            if re.search(rf"\b{re.escape(tech.lower())}\b", q):
                slots["technique"] = tech
                break

    if shape == ShapeId.Q15:
        match = re.search(r"tagged with (\w+)", q)
        if match:
            slots["technique"] = match.group(1).lower()

    # 5. استخراج المؤلف (Q2, Q8) — نلتقط الاسم بدقة وننظفه
    if shape in [ShapeId.Q2, ShapeId.Q8]:
        # نبحث عن "by author NAME" أو "by NAME" ثم نتوقف عند كلمات فصلية مثل "that" أو "who" أو "that use"
        match = re.search(
            r"by\s+(?:author\s+)?([A-Z0-9a-z\u00C0-\u017F][\w\s\-\']+?)(?:\s+that|\s+who|\s+that use|\s+that use|\s+using|\s+that have|\s+that contain|$)",
            question,
            re.IGNORECASE,
        )
        if match:
            name = match.group(1).strip()
            # إزالة أي بادئة "author" لو تسربت
            name = re.sub(r"^(author\s+)", "", name, flags=re.IGNORECASE).strip()
            slots["author"] = name

    return slots
