import re

def split_sentences(text):
    text = re.sub(r"\s+", " ", text or "").strip()
    if not text:
        return []
    return [
        s.strip()
        for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", text)
        if s.strip()
    ]

def extractive_summary(text, max_words=120, max_sentences=8):
    """
    Extract source sentences without generating new facts.
    Removes exact duplicate sentences before scoring.
    """
    raw_sentences = split_sentences(text)
    if not raw_sentences:
        return ""

    # Remove exact duplicate sentences while preserving original order.
    sentences = []
    seen = set()

    for sentence in raw_sentences:
        key = re.sub(r"\s+", " ", sentence).strip().casefold()
        if key not in seen:
            seen.add(key)
            sentences.append(sentence)

    stop = set(
        "the a an and or but if then is are was were be been being "
        "of to in on for by with from as at this that these those it its"
        .split()
    )

    words = re.findall(
        r"[A-Za-z0-9][A-Za-z0-9'-]*",
        " ".join(sentences).lower()
    )

    freq = {}
    for word in words:
        if word not in stop and len(word) > 2:
            freq[word] = freq.get(word, 0) + 1

    scored = []

    for i, sentence in enumerate(sentences):
        tokens = [
            word for word in re.findall(
                r"[A-Za-z0-9][A-Za-z0-9'-]*",
                sentence.lower()
            )
            if word not in stop
        ]

        score = sum(freq.get(word, 0) for word in tokens)
        score /= max(1, len(tokens)) ** 0.5
        score += max(0, 1 - i / max(1, len(sentences))) * 0.15

        scored.append((score, i, sentence))

    # Highest score first; original order breaks ties.
    ranked = sorted(scored, key=lambda item: (-item[0], item[1]))

    selected = sorted(ranked[:max_sentences], key=lambda item: item[1])

    result = []
    word_count = 0

    for _, _, sentence in selected:
        sentence_words = len(sentence.split())

        if word_count + sentence_words <= max_words:
            result.append(sentence)
            word_count += sentence_words

    if not result:
        return " ".join(sentences[0].split()[:max_words])

    return " ".join(result)
