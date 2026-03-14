"""ChromaDB client configuration."""
from datetime import datetime
import chromadb
from chromadb.config import Settings
from app.core.config import settings


class ChromaManager:
    """Manager for ChromaDB collections."""

    def __init__(self):
        self.client = None
        self._connect()

    def _connect(self):
        """Initialize ChromaDB client."""
        try:
            self.client = chromadb.HttpClient(
                host="localhost",
                port=8001,
                settings=Settings(allow_reset=True),
            )
            print("ChromaDB connection established successfully")
        except Exception as e:
            print(f"ChromaDB connection failed: {e}")
            print("ChromaDB functionality will be disabled")
            self.client = None

    def get_collection(self, event_id: str):
        """Get or create collection for an event."""
        if not self.client:
            return None

        collection_name = f"event_{event_id}_memory"
        try:
            collection = self.client.get_or_create_collection(
                name=collection_name,
                metadata={"event_id": event_id, "type": "agent_memory"},
            )
            return collection
        except Exception as e:
            print(f"Failed to get collection: {e}")
            return None

    def add_memory(
        self,
        event_id: str,
        agent_name: str,
        content: str,
        metadata: dict | None = None,
    ):
        """Add memory to event collection."""
        collection = self.get_collection(event_id)
        if not collection:
            return False

        doc_id = f"{agent_name}_{datetime.now().isoformat()}"
        meta = {"agent": agent_name, "timestamp": datetime.now().isoformat()}
        if metadata:
            meta.update(metadata)

        collection.add(
            ids=[doc_id],
            documents=[content],
            metadatas=[meta],
        )
        return True

    def query_memory(
        self,
        event_id: str,
        query: str,
        n_results: int = 5,
        agent_filter: str | None = None,
    ):
        """Query memories for similar content."""
        collection = self.get_collection(event_id)
        if not collection:
            return []

        where_filter = {"agent": agent_filter} if agent_filter else None

        results = collection.query(
            query_texts=[query],
            n_results=n_results,
            where=where_filter,
        )
        return results

    def delete_event_memory(self, event_id: str):
        """Delete all memory for an event."""
        if not self.client:
            return False

        collection_name = f"event_{event_id}_memory"
        try:
            self.client.delete_collection(name=collection_name)
            return True
        except Exception:
            return False

    def check_health(self) -> bool:
        """Check ChromaDB connection health."""
        if not self.client:
            return False
        try:
            self.client.heartbeat()
            return True
        except Exception:
            return False


# Global ChromaDB manager instance
chroma_manager = ChromaManager()
