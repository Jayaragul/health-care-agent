from memory import ConversationMemory
from harness import router

# First conversation
print('=== First Chat Turn ===')
response1 = router.route('I have diabetes')
print('Response:', response1[:80])

# Check memory
mem = ConversationMemory()
print()
print('=== Conversation History ===')
for turn in mem.conversation_history:
    content = turn['content'][:60] if len(turn['content']) > 60 else turn['content']
    print(turn['role'].upper() + ': ' + content)
