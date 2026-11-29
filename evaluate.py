import csv
import json
import re
from collections import Counter

RUN_NAME = "run_001"
LABELS_PATH = "data/eval_labels.csv"
RESULTS_PATH = f"data/results/{RUN_NAME}.jsonl"
EXTRAS_PATH = f"data/results/{RUN_NAME}_extras.csv"

def load_labels(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_results(path):
    results = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            record = json.loads(line)
            results[record["message_id"]] = record
    return results

def is_certain(row):
    return row["sure"] == "yes" and row["source"] != "unsure"

FILLERS = {"äh", "ähm", "ähh", "hm", "um", "uh", "erm", "ehm", "mhm"}

FUNCTION_WORDS = {
    "der", "die", "das", "den", "dem", "des", "ein", "eine", "einen", "einem", "einer", "eines",
    "mein", "meine", "meinen", "meinem", "meiner",
    "ich", "du", "er", "sie", "es", "wir", "ihr", "man", "mich", "mir", "dich", "dir", "sich",
    "und", "oder", "aber", "wie", "was", "wenn", "dass", "weil",
    "mit", "von", "zu", "zum", "zur", "in", "im", "auf", "für", "an", "am", "bei", "aus",
    "ist", "bin", "sind", "war", "hat", "habe", "hatte", "wird", "kann", "muss", "soll", "gibt",
    "so", "auch", "dann", "also", "ja", "nicht", "noch", "sehr", "hier", "da",
}


def words(text):
    tokens = re.findall(r"[\wäöüß]+", text.lower())
    return [t for t in tokens if t not in FILLERS]


def contains(text_a, text_b):
    a, b = " ".join(words(text_a)), " ".join(words(text_b))
    return bool(a) and bool(b) and (a in b or b in a)


def shares_content_word(text_a, text_b):
    shared = set(words(text_a)) & set(words(text_b))
    return len(shared - FUNCTION_WORDS) > 0


def find_match(label_text, model_mistakes):
    for mistake in model_mistakes:
        if contains(label_text, mistake["original"]):
            return mistake
    for mistake in model_mistakes:
        if shares_content_word(label_text, mistake["original"]):
            return mistake
    return None