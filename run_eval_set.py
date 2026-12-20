import csv
import json
import time
from pathlib import Path

from dotenv import load_dotenv
import anthropic

from corrector import analyze_message, MODEL

RUN_NAME = "run_001b"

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
            result, response = analyze_message(client, row["text"])
            record = {
                "run": RUN_NAME,
                "model": MODEL,
                "message_id": row["message_id"],
                "mistakes": result["mistakes"],
                "stop_reason": response.stop_reason,
                "input_tokens": response.usage.input_tokens,
                "output_tokens": response.usage.output_tokens,
            }
            total_input += response.usage.input_tokens
            total_output += response.usage.output_tokens
        except Exception as e:
            print("   failed:", e)
            record = {"run": RUN_NAME, "model": MODEL, "message_id": row["message_id"], "error": str(e)}

        f.write(json.dumps(record, ensure_ascii=False) + "\n")
        f.flush()
        #time.sleep(0.5) #needed to avoid rate-limiting when sending larger batches of requests

print("Done. Saved to", output_path)
print("Total input tokens:", total_input)
print("Total output tokens:", total_output)  