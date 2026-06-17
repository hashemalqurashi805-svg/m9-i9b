from .shapes import ShapeId

def detect_shape(question: str) -> ShapeId | None:
    q = question.lower().strip()

    # 1. القواعد المحددة (يجب أن تسبق أي قاعدة عامة)
    if "but not" in q:
        return ShapeId.Q14
    if "optionally tagged" in q:
        return ShapeId.Q15
    if "ranked by popularity" in q or "most popular" in q:
        return ShapeId.Q9
    if "under" in q and "minutes" in q:
        return ShapeId.Q10
    if "ingredients used in" in q:
        return ShapeId.Q11
    if "authors of" in q:
        return ShapeId.Q12
    if "require" in q:
        return ShapeId.Q7
    if "or any subtype" in q or "or any kind" in q:
        return ShapeId.Q13

    # 2. القواعد المركبة (حالات "use" / "with")
    # أولوية: "by author" داخل نفس الجملة يجب أن يُصنّف كـ Q8
    if "use" in q or "with" in q:
        if "by author" in q or "by the author" in q:
            return ShapeId.Q8

        # تفريق المطابخ: Sichuan/Asian -> Q5 (conjunction/subclass style)
        if any(c in q for c in ["sichuan", "asian"]):
            return ShapeId.Q5

        # Chinese/Italian -> Q6 (other canonical mapping)
        if any(c in q for c in ["chinese", "italian"]):
            return ShapeId.Q6

        # إذا لا يوجد مطبخ مذكور، فهذا سؤال عام عن مكون → Q1
        return ShapeId.Q1

    # 3. القواعد الهرمية (الأسئلة التي تطلب مطبخاً بدون "use")
    if "recipes" in q:
        if any(c in q for c in ["asian", "sichuan"]):
            return ShapeId.Q4
        if any(c in q for c in ["chinese", "italian"]):
            return ShapeId.Q3

    # 4. القاعدة الأخيرة
    if "by" in q:
        return ShapeId.Q2

    return None
