from lingua import Language, LanguageDetectorBuilder

detector = LanguageDetectorBuilder.from_languages(
    Language.ENGLISH, Language.GERMAN
).build()

def detect_language(text):
    total_words = len(text.split())
    if total_words < 5:
        return "short", 0.0

    german_words = 0
    for section in detector.detect_multiple_languages_of(text):
        if section.language == Language.GERMAN:
            german_words += section.word_count

    german_share = german_words/total_words

    if german_share >= 0.8:
        return "de", german_share
    if german_share <= 0.2:
        return "en", german_share
    return "mixed", german_share