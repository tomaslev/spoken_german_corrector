import json

CATEGORIES = [
    "case", "gender", "adjective ending", "verb position", "word order",
    "preposition", "verb conjugation", "reflexive pronoun",
    "infinitive construction", "missing verb or part", "compound formation",
    "word choice", "other",
]

SCHEMA = {
    "type": "object",
    "properties": {
        "mistakes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "original": {"type": "string"},
                    "correction": {"type": "string"},
                    "category": {"type": "string", "enum": CATEGORIES},
                    "source": {"type": "string", "enum": ["mine", "transcription", "unsure"]},
                    "severity": {"type": "string", "enum": ["error", "style"]},
                    "explanation": {"type": "string"},
                },
                "required": ["original", "correction", "category", "source", "severity", "explanation"],
                "additionalProperties": False
            },
        }
    },
    "required": ["mistakes"],
    "additionalProperties": False,
}

SYSTEM_PROMPT = """You analyse transcribed spoken German from a C1-level non-native speaker \
who is talking freely. The text was produced by speech recognition, not typed.

Find the speaker's real grammar and word-choice mistakes, judged by the standards \
of spoken German, not written German.

These are NOT mistakes, do not report them:
- Fillers (äh, ähm), repeated words, restarts and self-corrections
- Fragments and sentences that trail off
- Colloquial spoken forms such as weil + main-clause word order, hab, is, 'n
- Punctuation and capitalisation

An error inside a fragment the speaker abandons still counts (e.g. "von die" before a restart).

For each mistake, decide its source:
- "transcription": the speech recognition probably got it wrong. Test: would the \
transcribed text sound the same, or almost the same, as the correct version when \
spoken aloud? This includes spelling, split or merged words, das/dass, and English \
words the speaker said that were transcribed as German-looking words.
- "mine": the speaker said it wrong.
- "unsure": you cannot tell.

Severity: "error" if it is wrong, "style" if it is correct but unnatural.

Categories:
- case: wrong case after a preposition, verb or in a role, e.g. "von die" instead of "von der"
- gender: wrong article or pronoun gender for a noun, e.g. "das Punkt" instead of "der Punkt"
- adjective ending: wrong ending on an adjective, e.g. "die systematische Fragen"
- verb position: where the verb sits (verb-final in subordinate clauses, verb-second in main clauses)
- word order: the order of other elements, e.g. pronouns and adverbs ("sag bitte mir")
- preposition: wrong or missing preposition, e.g. "verknüpfen zu" instead of "verknüpfen mit"
- verb conjugation: wrong verb form or agreement with the subject
- reflexive pronoun: missing or wrong reflexive pronoun, e.g. "das merke ich" instead of "das merke ich mir"
- infinitive construction: wrong infinitive clause, e.g. missing "zu" or "um ... zu"
- missing verb or part: a required verb, object or other part is missing
- compound formation: wrong compound noun, e.g. a missing linking s ("Betrugarten")
- word choice: a wrong or unidiomatic word, e.g. "Entscheidungen machen" instead of "treffen"
- other: only if no other category fits

"original" must be copied exactly from the text, character for character, and contain \
only the few words that carry the mistake. Write explanations in English, one or two sentences.

If there are no mistakes, return an empty list."""

MODEL = "claude-haiku-5-5"

def get_response_text(response):
    for block in response.content:
        parts = []
        if block.type == "text":
            parts.append(block.text)
    return "\n\n".join(parts)

def analyze_message(client, text):
    response = client.messages.create(
        model=MODEL,
        max_tokens=8000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": text}],
        output_config={"format": {"type": "json_schema", "schema": SCHEMA}},
    )
    result_text = get_response_text(response)
    return json.loads(result_text), response

if __name__ == "__main__":
    from dotenv import load_dotenv
    import anthropic

    load_dotenv()
    client = anthropic.Anthropic()
    test_text = "Kannst du bitte das ganze Geschichte stichwortartig zusammenfassen?"
    result, response = analyze_message(client, test_text)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    print("stop reason:", response.stop_reason)