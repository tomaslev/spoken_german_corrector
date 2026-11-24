import csv
import json
import time
from pathlib import Path

from dotenv import load_dotenv
import anthropic

from corrector import analyze_message, MODEL

RUN_NAME = "run_001"

load_dotenv()
client = anthropic.Anthropic()

with open("data/eval_messages.csv", encoding="utf-8") as f:
    eval_messages = list(csv.DictReader(f))

print("eval messages:", len(eval_messages))

results_dir = Path("data/results")
results_dir.mkdir(parents=True, exist_ok=True)
output_path = results_dir / f"{RUN_NAME}.jsonl"

total_input = 0
total_output = 0

with open(output_path, "w", encoding="utf-8") as f:
    for i, row in enumerate(eval_messages, start=1):
        print(f"[{i}/{len(eval_messages)}] {row['message_id']}")
        try:
            