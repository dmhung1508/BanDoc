"""
LightRAG Demo with Ollama and Qdrant Vector Storage
Features:
- Uses Ollama directly for LLM and Embedding
- QdrantVectorDBStorage for vector storage
- Full conversation history support
- Interactive chat mode with history management
"""

import os
import asyncio
import nest_asyncio

from lightrag import LightRAG, QueryParam
from lightrag.llm.ollama import ollama_model_complete, ollama_embed
from lightrag.utils import EmbeddingFunc, logger

nest_asyncio.apply()

# =============================================================================
# CONFIGURATION
# =============================================================================

# Working directory for RAG storage
WORKING_DIR = os.environ.get("WORKING_DIR", "./rag_storage_qdrant")
print(f"WORKING_DIR: {WORKING_DIR}")

# Ollama Host configuration
OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
print(f"OLLAMA_HOST: {OLLAMA_HOST}")

# LLM Model configuration (Ollama model name)
LLM_MODEL = "deepseek-r1:1.5b"
print(f"LLM_MODEL: {LLM_MODEL}")

# Embedding Model configuration (Ollama model name)
EMBEDDING_MODEL = "bge-m3:latest"
print(f"EMBEDDING_MODEL: {EMBEDDING_MODEL}")

# Embedding dimension (depends on your embedding model)
# bge-m3: 1024, nomic-embed-text: 768, mxbai-embed-large: 1024
EMBEDDING_DIM = 1024
print(f"EMBEDDING_DIM: {EMBEDDING_DIM}")

EMBEDDING_MAX_TOKEN_SIZE = int(os.environ.get("EMBEDDING_MAX_TOKEN_SIZE", 8192))
print(f"EMBEDDING_MAX_TOKEN_SIZE: {EMBEDDING_MAX_TOKEN_SIZE}")

# Qdrant configuration
QDRANT_URL = "https://abb5fa61-e664-4879-a332-da6d4e9975ca.us-east4-0.gcp.cloud.qdrant.io:6333"
print(f"QDRANT_URL: {QDRANT_URL}")
QDRANT_API_KEY ='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIn0.adbS77BqGDc8oQhpkFLwjducQLE1XOUBs51PzzXVBkQ'

# LLM Options
LLM_NUM_CTX = int(os.environ.get("LLM_NUM_CTX", 32768))
LLM_TIMEOUT = int(os.environ.get("LLM_TIMEOUT", 300))

# Create working directory if not exists
if not os.path.exists(WORKING_DIR):
    os.makedirs(WORKING_DIR)
    print(f"Created working directory: {WORKING_DIR}")


# =============================================================================
# RAG INITIALIZATION
# =============================================================================

async def initialize_rag() -> LightRAG:
    """
    Initialize LightRAG with Ollama and Qdrant vector storage.
    
    Returns:
        LightRAG: Initialized RAG instance
    """
    # Initialize LightRAG with Ollama and Qdrant storage
    rag = LightRAG(
        working_dir=WORKING_DIR,
        # LLM Configuration - using Ollama
        llm_model_func=ollama_model_complete,
        llm_model_name=LLM_MODEL,
        llm_model_kwargs={
            "host": OLLAMA_HOST,
            "options": {"num_ctx": LLM_NUM_CTX},
            "timeout": LLM_TIMEOUT,
        },
        # Embedding Configuration - using Ollama
        embedding_func=EmbeddingFunc(
            embedding_dim=EMBEDDING_DIM,
            max_token_size=EMBEDDING_MAX_TOKEN_SIZE,
            func=lambda texts: ollama_embed(
                texts,
                embed_model=EMBEDDING_MODEL,
                host=OLLAMA_HOST,
            ),
        ),
        # Use Qdrant for vector storage
        vector_storage="QdrantVectorDBStorage",
        # Keep other storage as default (can change to Redis, MongoDB, etc.)
        kv_storage="JsonKVStorage",
        graph_storage="NetworkXStorage",
        doc_status_storage="JsonDocStatusStorage",
    )
    
    # Initialize storages
    await rag.initialize_storages()
    print("RAG initialized successfully with Ollama and Qdrant vector storage!")
    
    # Test embedding function
    test_text = ["This is a test sentence."]
    embedding = await rag.embedding_func(test_text)
    actual_dim = embedding.shape[1]
    print(f"Embedding test successful! Dimension: {actual_dim}")
    
    if actual_dim != EMBEDDING_DIM:
        logger.warning(f"Embedding dimension mismatch! Expected {EMBEDDING_DIM}, got {actual_dim}")
    
    return rag


# =============================================================================
# CONVERSATION HISTORY MANAGER
# =============================================================================

class ConversationHistory:
    """Manages conversation history for multi-turn dialogue."""
    
    def __init__(self, max_turns: int = 10):
        """
        Initialize conversation history manager.
        
        Args:
            max_turns: Maximum number of conversation turns to keep
        """
        self.history: list[dict[str, str]] = []
        self.max_turns = max_turns
    
    def add_message(self, role: str, content: str):
        """
        Add a message to the conversation history.
        
        Args:
            role: Either 'user' or 'assistant'
            content: The message content
        """
        self.history.append({
            "role": role,
            "content": content,
        })
        
        # Trim history if exceeds max turns (each turn = 2 messages)
        max_messages = self.max_turns * 2
        if len(self.history) > max_messages:
            self.history = self.history[-max_messages:]
    
    def get_history(self) -> list[dict[str, str]]:
        """Get the current conversation history."""
        return self.history.copy()
    
    def clear(self):
        """Clear the conversation history."""
        self.history = []
        print("Conversation history cleared.")
    
    def get_context_string(self) -> str:
        """Get conversation history as a formatted string."""
        if not self.history:
            return ""
        
        lines = []
        for msg in self.history:
            role = "User" if msg["role"] == "user" else "Assistant"
            lines.append(f"{role}: {msg['content']}")
        return "\n".join(lines)
    
    def __len__(self) -> int:
        return len(self.history)


# =============================================================================
# QUERY FUNCTIONS
# =============================================================================

def query_with_history(
    rag: LightRAG,
    query: str,
    conversation_history: ConversationHistory,
    mode: str = "hybrid",
    stream: bool = False,
) -> str:
    """
    Query the RAG system with conversation history.
    
    Args:
        rag: The LightRAG instance
        query: The user's query
        conversation_history: ConversationHistory instance
        mode: Query mode ('naive', 'local', 'global', 'hybrid', 'mix')
        stream: Whether to stream the response
    
    Returns:
        str: The response from the RAG system
    """
    # Create query parameters with conversation history
    param = QueryParam(
        mode=mode,
        stream=stream,
        conversation_history=conversation_history.get_history(),
    )
    
    # Execute query
    response = rag.query(query, param=param)
    
    # Update conversation history
    conversation_history.add_message("user", query)
    conversation_history.add_message("assistant", response)
    
    return response


async def aquery_with_history(
    rag: LightRAG,
    query: str,
    conversation_history: ConversationHistory,
    mode: str = "hybrid",
    stream: bool = False,
) -> str:
    """
    Async query the RAG system with conversation history.
    
    Args:
        rag: The LightRAG instance
        query: The user's query
        conversation_history: ConversationHistory instance
        mode: Query mode ('naive', 'local', 'global', 'hybrid', 'mix')
        stream: Whether to stream the response
    
    Returns:
        str: The response from the RAG system
    """
    # Create query parameters with conversation history
    param = QueryParam(
        mode=mode,
        stream=stream,
        conversation_history=conversation_history.get_history(),
    )
    
    # Execute async query
    response = await rag.aquery(query, param=param)
    
    # Update conversation history
    conversation_history.add_message("user", query)
    conversation_history.add_message("assistant", response)
    
    return response


async def aquery_with_history_stream(
    rag: LightRAG,
    query: str,
    conversation_history: ConversationHistory,
    mode: str = "hybrid",
):
    """
    Async streaming query the RAG system with conversation history.
    
    Args:
        rag: The LightRAG instance
        query: The user's query
        conversation_history: ConversationHistory instance
        mode: Query mode ('naive', 'local', 'global', 'hybrid', 'mix')
    
    Yields:
        str: Chunks of the response
    """
    # Create query parameters with conversation history
    param = QueryParam(
        mode=mode,
        stream=True,
        conversation_history=conversation_history.get_history(),
    )
    
    # Execute async streaming query
    full_response = ""
    async for chunk in await rag.aquery(query, param=param):
        full_response += chunk
        yield chunk
    
    # Update conversation history after streaming completes
    conversation_history.add_message("user", query)
    conversation_history.add_message("assistant", full_response)


# =============================================================================
# INTERACTIVE CHAT MODE
# =============================================================================

def interactive_chat(rag: LightRAG, default_mode: str = "hybrid"):
    """
    Start an interactive chat session with the RAG system.
    
    Args:
        rag: The LightRAG instance
        default_mode: Default query mode
    """
    print("\n" + "="*60)
    print("Welcome to LightRAG Interactive Chat!")
    print("="*60)
    print(f"LLM Model: {LLM_MODEL}")
    print(f"Embedding Model: {EMBEDDING_MODEL}")
    print(f"Default mode: {default_mode}")
    print("\nCommands:")
    print("  /mode <mode>  - Change query mode (naive, local, global, hybrid, mix)")
    print("  /history      - Show conversation history")
    print("  /clear        - Clear conversation history")
    print("  /insert <file> - Insert a document file")
    print("  /help         - Show this help message")
    print("  /quit         - Exit the chat")
    print("="*60 + "\n")
    
    conversation = ConversationHistory(max_turns=10)
    current_mode = default_mode
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            # Handle commands
            if user_input.startswith("/"):
                cmd_parts = user_input.split(maxsplit=1)
                cmd = cmd_parts[0].lower()
                
                if cmd == "/quit":
                    print("Goodbye!")
                    break
                elif cmd == "/clear":
                    conversation.clear()
                    continue
                elif cmd == "/history":
                    if len(conversation) == 0:
                        print("No conversation history.")
                    else:
                        print("\n--- Conversation History ---")
                        print(conversation.get_context_string())
                        print("--- End of History ---\n")
                    continue
                elif cmd == "/mode":
                    if len(cmd_parts) > 1:
                        new_mode = cmd_parts[1].lower()
                        if new_mode in ["naive", "local", "global", "hybrid", "mix"]:
                            current_mode = new_mode
                            print(f"Query mode changed to: {current_mode}")
                        else:
                            print(f"Invalid mode. Choose from: naive, local, global, hybrid, mix")
                    else:
                        print(f"Current mode: {current_mode}")
                    continue
                elif cmd == "/insert":
                    if len(cmd_parts) > 1:
                        file_path = cmd_parts[1]
                        try:
                            insert_document(rag, file_path)
                        except Exception as e:
                            print(f"Failed to insert document: {str(e)}")
                    else:
                        print("Usage: /insert <file_path>")
                    continue
                elif cmd == "/help":
                    print("\nCommands:")
                    print("  /mode <mode>  - Change query mode (naive, local, global, hybrid, mix)")
                    print("  /history      - Show conversation history")
                    print("  /clear        - Clear conversation history")
                    print("  /insert <file> - Insert a document file")
                    print("  /help         - Show this help message")
                    print("  /quit         - Exit the chat\n")
                    continue
                else:
                    print(f"Unknown command: {cmd}. Type /help for available commands.")
                    continue
            
            # Query the RAG system
            print(f"\nAssistant ({current_mode}): ", end="", flush=True)
            response = query_with_history(
                rag=rag,
                query=user_input,
                conversation_history=conversation,
                mode=current_mode,
            )
            print(response + "\n")
            
        except KeyboardInterrupt:
            print("\n\nInterrupted. Goodbye!")
            break
        except Exception as e:
            print(f"\nError: {str(e)}\n")


async def interactive_chat_async(rag: LightRAG, default_mode: str = "hybrid"):
    """
    Start an async interactive chat session with streaming support.
    
    Args:
        rag: The LightRAG instance
        default_mode: Default query mode
    """
    print("\n" + "="*60)
    print("Welcome to LightRAG Interactive Chat (Streaming Mode)!")
    print("="*60)
    print(f"LLM Model: {LLM_MODEL}")
    print(f"Embedding Model: {EMBEDDING_MODEL}")
    print(f"Default mode: {default_mode}")
    print("\nCommands:")
    print("  /mode <mode>  - Change query mode (naive, local, global, hybrid, mix)")
    print("  /history      - Show conversation history")
    print("  /clear        - Clear conversation history")
    print("  /insert <file> - Insert a document file")
    print("  /help         - Show this help message")
    print("  /quit         - Exit the chat")
    print("="*60 + "\n")
    
    conversation = ConversationHistory(max_turns=10)
    current_mode = default_mode
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            # Handle commands (same as sync version)
            if user_input.startswith("/"):
                cmd_parts = user_input.split(maxsplit=1)
                cmd = cmd_parts[0].lower()
                
                if cmd == "/quit":
                    print("Goodbye!")
                    break
                elif cmd == "/clear":
                    conversation.clear()
                    continue
                elif cmd == "/history":
                    if len(conversation) == 0:
                        print("No conversation history.")
                    else:
                        print("\n--- Conversation History ---")
                        print(conversation.get_context_string())
                        print("--- End of History ---\n")
                    continue
                elif cmd == "/mode":
                    if len(cmd_parts) > 1:
                        new_mode = cmd_parts[1].lower()
                        if new_mode in ["naive", "local", "global", "hybrid", "mix"]:
                            current_mode = new_mode
                            print(f"Query mode changed to: {current_mode}")
                        else:
                            print(f"Invalid mode. Choose from: naive, local, global, hybrid, mix")
                    else:
                        print(f"Current mode: {current_mode}")
                    continue
                elif cmd == "/insert":
                    if len(cmd_parts) > 1:
                        file_path = cmd_parts[1]
                        try:
                            await ainsert_document(rag, file_path)
                        except Exception as e:
                            print(f"Failed to insert document: {str(e)}")
                    else:
                        print("Usage: /insert <file_path>")
                    continue
                elif cmd == "/help":
                    print("\nCommands:")
                    print("  /mode <mode>  - Change query mode (naive, local, global, hybrid, mix)")
                    print("  /history      - Show conversation history")
                    print("  /clear        - Clear conversation history")
                    print("  /insert <file> - Insert a document file")
                    print("  /help         - Show this help message")
                    print("  /quit         - Exit the chat\n")
                    continue
                else:
                    print(f"Unknown command: {cmd}. Type /help for available commands.")
                    continue
            
            # Query the RAG system with streaming
            print(f"\nAssistant ({current_mode}): ", end="", flush=True)
            async for chunk in aquery_with_history_stream(
                rag=rag,
                query=user_input,
                conversation_history=conversation,
                mode=current_mode,
            ):
                print(chunk, end="", flush=True)
            print("\n")
            
        except KeyboardInterrupt:
            print("\n\nInterrupted. Goodbye!")
            break
        except Exception as e:
            print(f"\nError: {str(e)}\n")


# =============================================================================
# DOCUMENT INSERTION
# =============================================================================

def insert_document(rag: LightRAG, file_path: str):
    """
    Insert a document into the RAG system.
    
    Args:
        rag: The LightRAG instance
        file_path: Path to the document file
    """
    print(f"Inserting document: {file_path}")
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    rag.insert(content)
    print(f"Document inserted successfully! ({len(content)} characters)")


async def ainsert_document(rag: LightRAG, file_path: str):
    """
    Async insert a document into the RAG system.
    
    Args:
        rag: The LightRAG instance
        file_path: Path to the document file
    """
    print(f"Inserting document: {file_path}")
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    await rag.ainsert(content)
    print(f"Document inserted successfully! ({len(content)} characters)")


def insert_text(rag: LightRAG, text: str):
    """
    Insert text directly into the RAG system.
    
    Args:
        rag: The LightRAG instance
        text: The text content to insert
    """
    print(f"Inserting text ({len(text)} characters)...")
    rag.insert(text)
    print("Text inserted successfully!")


async def ainsert_text(rag: LightRAG, text: str):
    """
    Async insert text directly into the RAG system.
    
    Args:
        rag: The LightRAG instance
        text: The text content to insert
    """
    print(f"Inserting text ({len(text)} characters)...")
    await rag.ainsert(text)
    print("Text inserted successfully!")


# =============================================================================
# DEMO FUNCTIONS
# =============================================================================

def demo_all_modes(rag: LightRAG, query: str):
    """
    Demonstrate all query modes with the same query.
    
    Args:
        rag: The LightRAG instance
        query: The query to test
    """
    print(f"\nQuery: {query}")
    print("="*60)
    
    modes = ["naive", "local", "global", "hybrid", "mix"]
    
    for mode in modes:
        print(f"\n[{mode.upper()} MODE]")
        print("-"*40)
        try:
            response = rag.query(query, param=QueryParam(mode=mode))
            print(response)
        except Exception as e:
            print(f"Error: {str(e)}")
        print()


def demo_conversation(rag: LightRAG):
    """
    Demonstrate multi-turn conversation with history.
    
    Args:
        rag: The LightRAG instance
    """
    print("\n" + "="*60)
    print("Multi-turn Conversation Demo")
    print("="*60)
    
    conversation = ConversationHistory()
    
    queries = [
        "What are the main themes in the document?",
        "Can you elaborate on the first theme you mentioned?",
        "How does this relate to the other themes?",
    ]
    
    for query in queries:
        print(f"\nUser: {query}")
        response = query_with_history(
            rag=rag,
            query=query,
            conversation_history=conversation,
            mode="hybrid",
        )
        print(f"Assistant: {response}")
    
    print("\n--- Final Conversation History ---")
    print(f"Total turns: {len(conversation) // 2}")
    print(conversation.get_context_string())


# =============================================================================
# MAIN FUNCTION
# =============================================================================

def main():
    """Main function to run the LightRAG demo."""
    
    # Ensure Qdrant environment variables are set
    os.environ["QDRANT_URL"] = QDRANT_URL
    if QDRANT_API_KEY:
        os.environ["QDRANT_API_KEY"] = QDRANT_API_KEY
    
    # Initialize RAG
    print("\nInitializing LightRAG with Ollama and Qdrant...")
    rag = asyncio.run(initialize_rag())
    
    # Example: Insert a document (uncomment and modify path as needed)
    # insert_document(rag, "./book.txt")
    
    # Example: Insert text directly
    # sample_text = """
    # Artificial Intelligence (AI) is transforming the world in unprecedented ways.
    # Machine learning, a subset of AI, enables computers to learn from data.
    # Deep learning uses neural networks with multiple layers to process complex patterns.
    # Natural Language Processing (NLP) allows machines to understand human language.
    # Computer Vision enables machines to interpret and analyze visual information.
    # """
    # insert_text(rag, sample_text)
    
    # Demo: Test all query modes
    # demo_all_modes(rag, "What is artificial intelligence?")
    
    # Demo: Multi-turn conversation
    # demo_conversation(rag)
    
    # Start interactive chat
    interactive_chat(rag, default_mode="hybrid")


async def main_async():
    """Async main function with streaming support."""
    
    # Ensure Qdrant environment variables are set
    os.environ["QDRANT_URL"] = QDRANT_URL
    if QDRANT_API_KEY:
        os.environ["QDRANT_API_KEY"] = QDRANT_API_KEY
    
    # Initialize RAG
    print("\nInitializing LightRAG with Ollama and Qdrant...")
    rag = await initialize_rag()
    
    # Start interactive chat with streaming
    await interactive_chat_async(rag, default_mode="hybrid")


if __name__ == "__main__":
    # Use sync version (simpler)
    main()
    
    # Or use async version with streaming (uncomment below)
    # asyncio.run(main_async())
