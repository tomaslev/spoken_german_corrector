import json

with open ("data/conversations,json", encoding="utf-8") as f:
    conversations = json.load(f)

print("Converstations:", len(conversations))

first = conversations[0]
print("Conversation keys:", list(first.keys()))