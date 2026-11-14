import json
import random
import csv

with open("data/german_spoken_messages.jsonl", encoding="utf-8") as f:
    messages = [json.loads(line) for line in f]

    random.seed(42)
    sample = random.sample(messages, 20)

with open ("data/eval_messages.csv", "w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["message_id", "text"])
    for m in sample:
        writer.writerow([m["message_id"], m["text"]])

print("wrote", len(sample), "messages")