import json
from collections import Counter
from language_detector import detect_language

with open ("data/conversations.json", encoding="utf-8") as f:
    conversations = json.load(f)

print("Converstations:", len(conversations))

first = conversations[0]
print("Conversation keys:", list(first.keys()))

messages = first["chat_messages"]
print("Messages in first conversation:", len(messages))

first_message = messages[0]
print("Message keys:", list(first_message.keys()))
print("Sender:", first_message["sender"])
print("Text length:", len(first_message["text"]))

first_block = first_message["content"][0]
print ("Block keys:", list(first_block.keys()))

def is_voice_conversation(conversation):
    for message in conversation["chat_messages"]:
        for block in message["content"]:
            if "voice_spoken_chars" in block:
                return True
    return False

voice_conversations = []

for conversation in conversations:
    if is_voice_conversation(conversation):
        voice_conversations.append(conversation)

print("Voice-mode conversations:", len(voice_conversations))

for conversation in voice_conversations[:10]:
    print(conversation["created_at"][:10], conversation["name"])

def get_message_text(message):
    texts = []
    for block in message["content"]:
        if block["type"] == "text":
            texts.append(block["text"])
    return "/n".join(texts)

my_messages = []

for conversation in voice_conversations:
    for message in conversation["chat_messages"]:
        if message["sender"] != "human":
            continue
        text = get_message_text(message).strip()
        if not text:
            continue
        my_messages.append({
            "conversation_id": conversation["uuid"],
            "message_id": message["uuid"],
            "created_at": message["created_at"],
            "text": text,
        })

print("My messages in voice chats:", len(my_messages))

lengths = [len(m["text"].split()) for m in my_messages]
print("shortest:", min(lengths), "words")
print("longest:", max(lengths), "words")
print("average:", round(sum(lengths)/len(lengths)), "words")

for m in my_messages:
    label, share = detect_language(m["text"])
    m["language"] = label
    m["german_share"] = round(share, 2)

print(Counter(m["language"] for m in my_messages))