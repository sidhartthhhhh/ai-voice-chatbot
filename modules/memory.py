from langchain.memory import ConversationBufferMemory

def get_memory():
    """Initializes and returns a conversational memory buffer."""
    return ConversationBufferMemory()
