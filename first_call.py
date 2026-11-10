from dotenv import load_dotenv
import anthropic
import json

MODEL = "claude-haiku-5-5"

load_dotenv()
client = anthropic.Anthropic()

with open("data/german_spoken_messages.jsonl", encoding="utf-8") as f:
    first_line = f.readline()

message = json.loads(first_line)
text = message["text"]

response = client.messages.create(
    model=MODEL,
    max_tokens=4000,
    thinking={"type": "adaptive", "display": "summarized"},
    messages=[
        {"role": "user", "content": f"Find the grammar mistakes in this German text:\n\n{text}"}
    ]
)

def get_response_text(response):
    for block in response.content:
        parts = []
        if block.type == "text":
            parts.append(block.text)
    return "\n\n".join(parts)

def get_response_thinking(response):
    parts = []
    for block in response.content:
        if block.type == "thinking":
            parts.append(block.thinking)
    return "\n\n".join(parts)

print("response text:", get_response_text(response))
print()
print("thinking summary:", get_response_thinking(response))
print("stop reason", response.stop_reason)
print("input tokens:", response.usage.input_tokens)
print("output tokens:", response.usage.output_tokens)
print("thinking tokens:", response.usage.output_tokens_details.thinking_tokens)
