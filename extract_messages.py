import json
from collections import Counter
from language_detector import detect_language
from spoken_detector import spoken_signals, is_spoken

with open ("data/conversations.json", encoding="utf-8") as f:
    conversations = json.load(f)

print("Converstations:", len(conversations))

def has_voice_marker(message):
    for block in message["content"]:
        if "voice_spoken_chars" in block:
            return True
        return False

def get_replies(conversation):
    replies = {}
    for message in conversation["chat_messages"]:
        parent_id = message["parent_message_uuid"]
        replies.setdefault(parent_id, []).append(message)
    return replies

def get_message_text(message):
    texts = []
    for block in message["content"]:
        if block["type"] == "text":
            texts.append(block["text"])
    return "\n".join(texts)

my_messages = []

for conversation in conversations:
    replies = get_replies(conversation)
    for message in conversation["chat_messages"]:
        if message["sender"] != "human":
            continue
        text = get_message_text(message).strip()
        if not text:
            continue

        voice_turn = False
        for reply in replies.get(message["uuid"], []):
            if has_voice_marker(reply):
                voice_turn = True

        my_messages.append({
            "conversation_id": conversation["uuid"],
            "message_id": message["uuid"],
            "created_at": message["created_at"],
            "voice_turn": voice_turn,
            "text": text,
        })

print("My messages:", len(my_messages))
print("Certain voice turns:", sum(m["voice_turn"] for m in my_messages))

lengths = [len(m["text"].split()) for m in my_messages]
print("shortest:", min(lengths), "words")
print("longest:", max(lengths), "words")
print("average:", round(sum(lengths)/len(lengths)), "words")

for m in my_messages:
    label, share = detect_language(m["text"])
    m["language"] = label
    m["german_share"] = round(share, 2)
    m["spoken_signals"] = spoken_signals(m["text"])
    m["is_spoken"] = is_spoken(m["text"])

print(Counter(m["language"] for m in my_messages))

voice_turns = [m for m in my_messages if m["voice_turn"] and m["language"] != "short"]
caught = sum(m["is_spoken"] for m in voice_turns)
print(f"rules catches {caught} of {len(voice_turns)} certain voice turns")

print(Counter(s for m in my_messages for s in m["spoken_signals"]))

def save_jsonl(records, path):
    with open(path, "w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

german_messages = [
    m for m in my_messages
    if m["language"] == "de" and m["is_spoken"]
    ]

save_jsonl(my_messages, "data/all_messages_labeled.jsonl")
save_jsonl(german_messages, "data/german_spoken_messages.jsonl") 

print("saved", len(my_messages), "labeled messages and", len(german_messages), "German messages")

sample = [
    m for m in german_messages
    if not m["voice_turn"]
][:10]

for m in sample:
    print(m["message_id"], m["spoken_signals"])
    print(m["text"][:300])
    print("---")