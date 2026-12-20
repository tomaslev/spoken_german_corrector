import csv
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

RUN_NAME = "run_001b"
LABELS_PATH = "data/eval_labels.csv"
RESULTS_PATH = f"data/results/{RUN_NAME}.jsonl"
EXTRAS_PATH = f"data/results/{RUN_NAME}_extras.csv"
REPORT_PATH = f"data/results/{RUN_NAME}_report.txt"  
SUMMARY_PATH = Path("eval_summary.csv")


# ---------- Loading ----------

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


# ---------- Report helper ----------

report_lines = []


def report(*parts):
    line = " ".join(str(p) for p in parts)
    print(line)
    report_lines.append(line)


# ---------- Matching ----------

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


# ---------- Scoring ----------

labels = load_labels(LABELS_PATH)
results = load_results(RESULTS_PATH)

labelled_ids = {row["message_id"] for row in labels}
failed = {mid for mid, rec in results.items() if "error" in rec }

report("Label rows:", len(labels))
report("Messages labelled:", len(labelled_ids), "| results:", len(results), "| failed:", len(failed))
report("Labelled but no result:", labelled_ids - set(results))

hits_mine = []
misses_mine = []
transcription_outcomes = Counter()
matched_uncertain = 0
extras = []

for message_id in sorted(labelled_ids - failed):
    label_rows = [
        row for row in labels
        if row["message_id"] == message_id and row["category"] != "none"
    ]
    model_mistakes = results[message_id]["mistakes"]
    matched_ids = set()

    for label in label_rows:
        mistake = find_match(label["original"], model_mistakes)
        if mistake is not None:
            matched_ids.add(id(mistake))

        if not is_certain(label):
            if mistake is not None:
                matched_uncertain += 1
        elif label["source"] == "mine":
            if mistake is None:
                misses_mine.append(label)
            else:
                hits_mine.append((label, mistake))
        elif label["source"] == "transcription":
            if mistake is None:
                transcription_outcomes["not flagged"] += 1
            else:
                transcription_outcomes[f"flagged as {mistake['source']}"] += 1

    for mistake in model_mistakes:
        if id(mistake) not in matched_ids:
            extras.append({"message_id": message_id, **mistake})


# ---------- Report ----------

total_mine = len(hits_mine) + len(misses_mine)
category_agree = sum(1 for label, mistake in hits_mine if label["category"] == mistake["category"])  

report()                                                                                   
report(f"=== {RUN_NAME} ===")                                                              
report(f"Recall (my mistakes): {len(hits_mine)} of {total_mine} = {len(hits_mine) / total_mine:.0%}")  

for field in ["category", "source", "severity"]:
    agree = sum(1 for label, mistake in hits_mine if label[field] == mistake[field])
    report(f"  {field} agreement on hits: {agree} of {len(hits_mine)}")                    

report("Transcription errors:", dict(transcription_outcomes))                              
report("Findings matching an uncertain label:", matched_uncertain)                         
report("Extras:", len(extras), dict(Counter(e["source"] for e in extras)))                 

report()                                                                                   
report("Misses:")                                                                          
for label in misses_mine:
    report(f"  [{label['category']}] {label['original']}  ->  {label['correction']}")     

report()                                                                                   
report("Category disagreements:")                                                          
for label, mistake in hits_mine:
    if label["category"] != mistake["category"]:
        report(f"  {label['original']}: mine = {label['category']}, model = {mistake['category']}")  


# ---------- Save extras ----------

with open(EXTRAS_PATH, "w", encoding="utf-8", newline="") as f:
    fields = ["message_id", "original", "correction", "category", "source", "severity", "explanation", "verdict"]
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    for extra in extras:
        writer.writerow({**extra, "verdict": ""})

report()
report("Extras saved to", EXTRAS_PATH)

# ---------- Save report ----------                 # NEW (whole section)

with open(REPORT_PATH, "w", encoding="utf-8") as f:
    f.write("\n".join(report_lines) + "\n")

print("Report saved to", REPORT_PATH)



# ---------- Append to summary ----------  

summary = {
    "run": RUN_NAME,
    "date": date.today().isoformat(),
    "model": next(iter(results.values()))["model"],
    "recall": round(len(hits_mine) / total_mine, 3),
    "hits": len(hits_mine),
    "labelled": total_mine,
    "category_agreement": category_agree,
    "transcription_as_mine": transcription_outcomes["flagged as mine"],
    "extras": len(extras),
    "extras_mine": sum(1 for e in extras if e["source"] == "mine"),
    "notes": "",
}

write_header = not SUMMARY_PATH.exists()
with open(SUMMARY_PATH, "a", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(summary))
    if write_header:
        writer.writeheader()
    writer.writerow(summary)

print("Summary row added to", SUMMARY_PATH)