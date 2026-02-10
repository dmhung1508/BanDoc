"""
Professional avatar generation prompts for different story genres.
Optimized for DALL-E 3 generation with circular crop for app avatars.
"""

GENRE_AVATAR_PROMPTS = {
    # 1. Ngôn tình / Romance (modern & ancient)
    "ngon_tinh": {
        "keywords": ["ngôn tình", "romance", "tình cảm", "love", "romantic"],
        "template": """Create an avatar for a romance (ngôn tình) novel reading app, suitable for both modern urban romance and ancient/historical settings. Feature {character_description}, age {age}, with romantic, captivating presence: soft longing expression, sparkling eyes, gently flowing hair, wearing {attire}. Background softly blurred with dreamy elements like {background}. Cinematic photo-realistic style with artistic editing, soft grain, balanced cool-warm tones (blue + golden light), moderate contrast, high detail 4K, face occupying 70–80% of frame, circular crop optimized for app avatar.""",
        "default_attire": "elegant modern attire (flowing dress, suit) or stylized hanfu/qipao",
        "default_background": "rainy city night, vintage café, cherry blossoms, or moonlit palace garden",
    },
    # 2. Xuyên không / Time travel & Historical fantasy
    "xuyen_khong": {
        "keywords": [
            "xuyên không",
            "time travel",
            "transmigration",
            "rebirth",
            "trọng sinh",
        ],
        "template": """Generate an avatar for time-travel (xuyên không) and historical fantasy stories in a reading app. The character is {character_description}, age {age}, who has transmigrated, dressed in a fusion of modern casual clothing mixed with ancient Chinese/Vietnamese-inspired robes or accessories (e.g., modern hoodie under hanfu elements). Pose confident or surprised, standing in a portal-like scene blending eras: ancient palace with floating cherry petals and subtle modern city lights in background. Modern 2D anime-inspired illustration, vibrant yet elegant colors, clean linework, expressive wide eyes conveying wonder and determination, soft glowing effects, high resolution 4K, minimal background complexity for circular avatar use.""",
        "default_attire": "fusion of modern casual clothing mixed with ancient robes",
        "default_background": "portal scene blending ancient palace and modern city",
    },
    # 3. Tiên hiệp / Cultivation & Xianxia
    "tien_hiep": {
        "keywords": ["tiên hiệp", "cultivation", "xianxia", "tu tiên", "immortal"],
        "template": """Create an epic avatar for xianxia/cultivation (tiên hiệp) novels in a mobile reading app. Depict {character_description}, age {age}, in flowing immortal robes, long hair billowing, holding a glowing sword or spiritual orb, surrounded by floating energy particles, mist, ancient mountains, or celestial clouds. Expression focused and transcendent, eyes emitting subtle light. Highly detailed 2D fantasy illustration in semi-realistic anime style, rich color palette with blues, purples, and gold accents, dramatic lighting, ethereal atmosphere, 4K quality, composed for circular avatar with face and upper body centered.""",
        "default_attire": "flowing immortal cultivation robes",
        "default_background": "ancient mountains, mist, and celestial clouds",
    },
    # 4. Hệ thống / System & LitRPG
    "he_thong": {
        "keywords": ["hệ thống", "system", "litrpg", "game", "gaming"],
        "template": """Design an avatar for system/LitRPG (hệ thống) genre stories on a reading app. Show {character_description}, age {age}, wearing casual streetwear or light armor, with holographic system interface floating around (status bars, skill icons, glowing blue panels). Expression confident and strategic, slight smirk, in a blended real-world + game environment (city street with digital overlays). Clean modern illustration style with cyber-futuristic elements, vibrant neon accents on blue-cyan palette, sharp details, high resolution 4K, optimized circular format focusing on face and interface elements.""",
        "default_attire": "casual streetwear or light armor with holographic interfaces",
        "default_background": "city street with digital game overlays",
    },
    # 5. Đam mỹ / Boys' Love (BL)
    "dam_my": {
        "keywords": ["đam mỹ", "bl", "boys love", "yaoi", "danmei"],
        "template": """Create a gentle, romantic avatar for boys' love (đam mỹ) novels in a reading application. Feature {character_description}, age {age}, with soft gaze, light blush, subtle smile, wearing modern stylish clothing or school uniform. Background softly blurred with pastel tones (pink, lavender, soft blue), cherry blossoms or warm lamplight. Delicate 2D anime-style illustration, warm and tender color scheme, clean elegant linework, emotional and affectionate atmosphere, high detail 4K, circular crop emphasizing face and gentle expression.""",
        "default_attire": "modern stylish clothing or school uniform",
        "default_background": "pastel tones with cherry blossoms or warm lamplight",
    },
    # 6. Kinh dị / Horror & Mystery
    "kinh_di": {
        "keywords": [
            "kinh dị",
            "horror",
            "mystery",
            "trinh thám",
            "detective",
            "thriller",
        ],
        "template": """Generate a suspenseful avatar for horror and mystery (kinh dị, trinh thám) stories. Portray {character_description}, age {age}, with intense, wary expression, shadowed eyes, slight tension in posture, wearing a dark coat or simple attire. Background dimly lit with eerie fog, abandoned mansion, rainy alley, or subtle supernatural hints (glowing eyes in shadow). Semi-realistic photo style with cinematic dark tones, high contrast, cool blue-gray palette with red accents, grainy texture for atmosphere, 4K quality, face-focused circular avatar suitable for app icon.""",
        "default_attire": "dark coat or simple detective attire",
        "default_background": "dimly lit with eerie fog, rainy alley, or abandoned mansion",
    },
    # 7. Truyện teen / Youth & Coming-of-age
    "truyen_teen": {
        "keywords": [
            "truyện teen",
            "youth",
            "teen",
            "school life",
            "học đường",
            "thanh xuân",
        ],
        "template": """Create a cheerful avatar for teen/youth stories (truyện teen, school life) in a reading app. Depict {character_description}, age {age}, in school uniform or casual trendy clothes, bright smile, energetic pose, perhaps with backpack or holding books/phone. Background vibrant school campus, cherry blossom path, or city park. Cute and colorful anime style illustration, pastel and lively palette, clean fun linework, positive and relatable vibe, high resolution 4K, perfectly suited for circular avatar format.""",
        "default_attire": "school uniform or casual trendy youth clothing",
        "default_background": "vibrant school campus, cherry blossom path, or city park",
    },
    # 8. Cổ tích / Fairy tale & Mythology (fallback for traditional stories)
    "co_tich": {
        "keywords": [
            "cổ tích",
            "fairy tale",
            "thần thoại",
            "mythology",
            "truyền thuyết",
            "legend",
            "ngụ ngôn",
        ],
        "template": """A Studio Ghibli style anime illustration of {character_description}, age {age}, with big expressive eyes, {hair_description}, {expression}, wearing {attire}. {background}. Hand-drawn animation style, vibrant colors, highly detailed, 2D anime art, warm and nostalgic atmosphere, traditional storytelling aesthetic, circular composition optimized for avatar, 4K resolution.""",
        "default_attire": "traditional ancient Vietnamese clothing appropriate for the era",
        "default_background": "Warm village or nature background with soft lighting",
    },
    # 9. Hiện đại / Modern realistic (fallback)
    "hien_dai": {
        "keywords": ["hiện đại", "modern", "contemporary", "realistic"],
        "template": """A realistic portrait photograph of {character_description}, age {age}, with {physical_features}, {expression}, wearing {attire}. {background}. Professional portrait photography, 8k resolution, highly detailed, cinematic lighting, photorealistic, natural skin texture, sharp focus on face, circular crop for app avatar.""",
        "default_attire": "modern casual or professional attire",
        "default_background": "Soft blurred background with natural lighting",
    },
}


def detect_genre_from_text(
    text: str, entities: list = None, relationships: list = None
) -> str:
    """
    Detect story genre from text content, entities, and relationships.

    Args:
        text: Story content or description
        entities: List of entity names/descriptions
        relationships: List of relationship descriptions

    Returns:
        Genre key (e.g., 'ngon_tinh', 'xuyen_khong', etc.)
    """
    text_lower = text.lower()

    # Combine all text sources
    all_text = text_lower
    if entities:
        all_text += " " + " ".join(str(e).lower() for e in entities)
    if relationships:
        all_text += " " + " ".join(str(r).lower() for r in relationships)

    # Priority-based detection (high-priority genres first)

    # 1. System/LitRPG (very specific keywords)
    if any(
        kw in all_text
        for kw in ["hệ thống", "system", "level", "skill", "quest", "status", "vô địch"]
    ):
        return "he_thong"

    # 2. Time travel (very specific keywords)
    if any(
        kw in all_text
        for kw in [
            "xuyên",
            "xuyên không",
            "trọng sinh",
            "transmigrat",
            "reborn",
            "portal",
            "穿越",
        ]
    ):
        return "xuyen_khong"

    # 3. Cultivation (very specific keywords)
    if any(
        kw in all_text
        for kw in [
            "tu tiên",
            "tu luyện",
            "cultivation",
            "immortal",
            "kim đan",
            "linh khí",
            "tiên hiệp",
        ]
    ):
        return "tien_hiep"

    # 4. Horror/Mystery (specific keywords) - be careful with "quỷ" vs "yêu quái" (fairy tale monster)
    horror_keywords = [
        "kinh dị",
        "horror",
        "ghost",
        "murder",
        "giết người",
        "thám tử",
        "detective",
        "điều tra",
        "investigate",
        "bí ẩn",
    ]

    # Check for horror context (not just monsters in fairy tales)
    has_horror = any(kw in all_text for kw in horror_keywords)

    # "ma", "quỷ" could be horror OR fairy tale - need context
    if has_horror or (
        "ma" in all_text and any(kw in all_text for kw in ["haunted", "sợ", "kinh"])
    ):
        return "kinh_di"

    # 5. Teen/School (specific keywords)
    if any(
        kw in all_text
        for kw in [
            "học sinh",
            "student",
            "school",
            "trường",
            "lớp",
            "class",
            "campus",
            "cấp 3",
            "đại học",
        ]
    ):
        # Check if it's BL teen or regular teen
        if any(kw in all_text for kw in ["đam mỹ", "bl", "boys love", "yaoi"]):
            return "dam_my"
        return "truyen_teen"

    # 6. BL/Danmei (specific keywords)
    if any(
        kw in all_text for kw in ["đam mỹ", "bl", "boys love", "yaoi", "danmei", "耽美"]
    ):
        return "dam_my"

    # 7. Romance vs Fairy tale (context-based)
    romance_indicators = [
        "yêu",
        "tình",
        "love",
        "romance",
        "hôn",
        "kiss",
        "heart",
        "ceo",
        "tổng tài",
    ]
    romance_score = sum(1 for kw in romance_indicators if kw in all_text)

    fairy_tale_indicators = [
        "ngày xưa",
        "cổ tích",
        "fairy tale",
        "thần thoại",
        "truyền thuyết",
        "yêu quái",
        "thần",
        "tiên",
        "rồng",
        "phượng",
    ]
    fairy_tale_score = sum(1 for kw in fairy_tale_indicators if kw in all_text)

    # Check for ancient context
    ancient_indicators = [
        "vua",
        "hoàng",
        "công chúa",
        "hoàng đế",
        "cung điện",
        "palace",
        "ancient",
        "cổ đại",
    ]
    has_ancient = any(kw in all_text for kw in ancient_indicators)

    if has_ancient or romance_score > 0 or fairy_tale_score > 0:
        # Modern romance vs ancient fairy tale
        modern_indicators = [
            "hiện đại",
            "modern",
            "ceo",
            "công ty",
            "văn phòng",
            "office",
            "thành phố",
            "city",
        ]
        is_modern = any(kw in all_text for kw in modern_indicators)

        if is_modern or romance_score > fairy_tale_score:
            return "ngon_tinh"
        elif fairy_tale_score > 0 or has_ancient:
            return "co_tich"

    # Default fallback
    if any(kw in all_text for kw in ["ngày xưa", "cổ đại", "ancient", "traditional"]):
        return "co_tich"
    else:
        return "hien_dai"


def generate_avatar_prompt(
    character_name: str,
    character_description: str,
    age: str = "young adult",
    gender: str = "person",
    physical_features: str = "",
    expression: str = "confident and determined",
    attire: str = None,
    background: str = None,
    story_context: str = "",
    detected_genre: str = None,
) -> str:
    """
    Generate optimized DALL-E 3 prompt for character avatar based on genre.

    Args:
        character_name: Name of the character
        character_description: Description from story analysis
        age: Character age (e.g., "3-year-old", "young adult", "middle-aged")
        gender: Gender descriptor (e.g., "male", "female", "person")
        physical_features: Specific features (hair, eyes, face, etc.)
        expression: Facial expression
        attire: Clothing description (uses genre default if None)
        background: Background description (uses genre default if None)
        story_context: Full story context for genre detection
        detected_genre: Pre-detected genre key (if None, will auto-detect)

    Returns:
        Complete DALL-E 3 prompt string
    """
    # Auto-detect genre if not provided
    if detected_genre is None:
        detected_genre = detect_genre_from_text(
            text=story_context + " " + character_description, entities=[character_name]
        )

    # DEBUG: Print detected genre
    import sys

    print(
        f"[DEBUG generate_avatar_prompt] detected_genre = {detected_genre}",
        file=sys.stderr,
    )

    # Get genre template
    genre_data = GENRE_AVATAR_PROMPTS.get(
        detected_genre, GENRE_AVATAR_PROMPTS["hien_dai"]
    )
    template = genre_data["template"]

    # DEBUG: Print template preview
    print(
        f"[DEBUG generate_avatar_prompt] template starts with: {template[:50]}",
        file=sys.stderr,
    )

    # Build character description
    char_desc_parts = []
    if age:
        char_desc_parts.append(f"{age}")
    if gender:
        char_desc_parts.append(gender)
    if character_description:
        char_desc_parts.append(character_description)

    char_desc = " ".join(char_desc_parts) if char_desc_parts else "a character"

    # Use defaults if not provided
    if attire is None:
        attire = genre_data.get("default_attire", "appropriate attire")
    if background is None:
        background = genre_data.get("default_background", "suitable background")

    # Build prompt from template
    # Prepare all possible placeholders
    format_args = {
        "character_description": char_desc,
        "age": age or "appropriate age",
        "attire": attire,
        "background": background,
        "physical_features": physical_features or "distinctive features",
        "expression": expression,
        "hair_description": physical_features.split(",")[0].strip()
        if physical_features and "," in physical_features
        else (physical_features or "neat hair"),
    }

    # Format template (only uses placeholders that exist in template)
    try:
        prompt = template.format(**format_args)
    except KeyError as e:
        # Fallback if template has unexpected placeholders
        print(f"Warning: Template formatting error for genre '{detected_genre}': {e}")
        prompt = template

    return prompt


# Example usage
if __name__ == "__main__":
    # Test genre detection
    test_cases = [
        ("Thạch Sanh cứu công chúa khỏi yêu quái", "co_tich"),
        ("Cô gái xuyên vào thế giới cổ đại trở thành hoàng hậu", "xuyen_khong"),
        ("Tu tiên giả đạt đến cảnh giới kim đan", "tien_hiep"),
        ("Nhận được hệ thống vô địch sau khi trọng sinh", "he_thong"),
        ("Thám tử điều tra vụ án giết người bí ẩn", "kinh_di"),
        ("Học sinh cấp 3 yêu thầm bạn cùng lớp", "truyen_teen"),
        ("CEO lạnh lùng phải lòng cô thư ký", "ngon_tinh"),
    ]

    print("=== Genre Detection Tests ===")
    for text, expected in test_cases:
        detected = detect_genre_from_text(text)
        status = "✓" if detected == expected else "✗"
        print(f"{status} '{text[:40]}...' → {detected} (expected: {expected})")

    print("\n=== Sample Avatar Prompts ===")
    # Test prompt generation
    story_ctx = "Thạch Sanh là một chàng trai dũng cảm cứu công chúa khỏi yêu quái"
    detected_genre = detect_genre_from_text(story_ctx)

    sample_prompt = generate_avatar_prompt(
        character_name="Thạch Sanh",
        character_description="a brave young man",
        age="young adult",
        gender="male",
        physical_features="strong build, determined eyes, short black hair",
        story_context=story_ctx,
    )
    print(f"\nStory: {story_ctx}")
    print(f"Detected Genre: {detected_genre}")
    print(f"Prompt: {sample_prompt[:200]}...")
