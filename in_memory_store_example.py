from langgraph.store.memory import InMemoryStore
import uuid

# Initialize the memory store
in_memory_store = InMemoryStore()

user_id = "1"

namespace_for_memory = (user_id,"memories")

# store memory
memory_id = str(uuid.uuid4())
memory = {"food_perference": "I like pizza"}
in_memory_store.put(namespace_for_memory,memory_id,memory)

# element in in_memory_store is dict: key must be unique.
memory_id = str(uuid.uuid4())
in_memory_store.put(namespace_for_memory,memory_id,memory)

# retrive the stored memorues
memories = in_memory_store.search(namespace_for_memory)
print(len(memories))