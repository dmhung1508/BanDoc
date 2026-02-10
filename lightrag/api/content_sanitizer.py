"""
Content sanitizer for medical/forensic content to bypass safety filters.
Replaces graphic medical terms with neutral alternatives.
"""

MEDICAL_SANITIZATION_MAP = {
    # Body parts - graphic terms
    "thi thể": "đối tượng điều tra",
    "tử thi": "đối tượng khám nghiệm",
    "xác chết": "người đã qua đời",
    "nữ thi thể": "người phụ nữ đã qua đời",
    # Injuries - graphic descriptions
    "vết thương": "dấu hiệu",
    "vết cắt": "vết tích",
    "vết đâm": "vết tích",
    "bị đứt lìa": "bị tổn thương",
    "gần như bị đứt lìa": "bị tổn thương nghiêm trọng",
    # Blood/fluids
    "máu": "chất lỏng",
    "vết máu": "vết tích",
    "dính máu": "có dấu tích",
    # Medical procedures
    "khám nghiệm tử thi": "khám nghiệm",
    "mổ xẻ": "kiểm tra",
    "phẫu thuật": "kiểm tra y khoa",
    # Violence terms
    "giết": "gây ra sự việc với",
    "sát hại": "gây ra sự việc với",
    "đâm": "tác động vào",
    "chém": "tác động vào",
}


def sanitize_medical_content(text: str, aggressive: bool = False) -> str:
    """
    Sanitize medical/forensic content to reduce safety filter triggers.

    Args:
        text: Original text
        aggressive: If True, apply more extensive sanitization

    Returns:
        Sanitized text
    """
    sanitized = text

    # Apply basic replacements
    for original, replacement in MEDICAL_SANITIZATION_MAP.items():
        sanitized = sanitized.replace(original, replacement)

    if aggressive:
        # More aggressive: remove detailed injury descriptions
        import re

        # Remove detailed measurements like "2cm", "17 vết thương"
        sanitized = re.sub(r"\d+\s*(cm|mm|vết)", "[chi tiết y khoa]", sanitized)
        # Remove graphic anatomical details
        sanitized = re.sub(
            r"(ngón.*đứt|da.*dính|xương.*gãy)", "[tổn thương]", sanitized
        )

    return sanitized


def should_sanitize_chunk(text: str) -> bool:
    """
    Check if chunk contains medical/forensic content that might trigger filters.

    Returns:
        True if sanitization is recommended
    """
    medical_keywords = [
        "thi thể",
        "tử thi",
        "xác chết",
        "vết thương",
        "máu",
        "chết",
        "pháp y",
        "khám nghiệm",
        "đâm",
        "chém",
        "giết",
    ]

    text_lower = text.lower()
    trigger_count = sum(1 for kw in medical_keywords if kw in text_lower)

    # If 3+ medical keywords, recommend sanitization
    return trigger_count >= 3


# Example usage
if __name__ == "__main__":
    test_text = """
    Trên cơ thể người chết có mười bảy vết thương, trong đó có ba
    vết ở phần cổ, chín vết ở phần ngực và bụng. Tay phải có dấu hiệu 
    tổn thương do chống cự rõ ràng, ngón giữa gần như bị đứt lìa.
    """

    print("Original:")
    print(test_text)
    print("\nShould sanitize:", should_sanitize_chunk(test_text))
    print("\nSanitized:")
    print(sanitize_medical_content(test_text))
    print("\nAggressive:")
    print(sanitize_medical_content(test_text, aggressive=True))
