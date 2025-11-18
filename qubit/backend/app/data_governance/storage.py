"""Data & Governance Layer - Storage abstractions"""

from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod
from datetime import datetime
import json


class EventMesh(ABC):
    """Event Mesh wrapper (Kafka/EventHub interface)"""
    
    @abstractmethod
    def publish(self, topic: str, event: Dict[str, Any]) -> bool:
        """Publish an event to the mesh"""
        pass
    
    @abstractmethod
    def subscribe(self, topic: str, callback: callable):
        """Subscribe to events from a topic"""
        pass


class InMemoryEventMesh(EventMesh):
    """In-memory stub implementation of EventMesh"""
    
    def __init__(self):
        self.events: List[Dict[str, Any]] = []
        self.subscribers: Dict[str, List[callable]] = {}
    
    def publish(self, topic: str, event: Dict[str, Any]) -> bool:
        """Publish event (stub)"""
        event_record = {
            "topic": topic,
            "event": event,
            "timestamp": datetime.now().isoformat()
        }
        self.events.append(event_record)
        
        # Notify subscribers
        for callback in self.subscribers.get(topic, []):
            try:
                callback(event)
            except Exception as e:
                print(f"Error in subscriber callback: {e}")
        
        return True
    
    def subscribe(self, topic: str, callback: callable):
        """Subscribe to topic (stub)"""
        if topic not in self.subscribers:
            self.subscribers[topic] = []
        self.subscribers[topic].append(callback)
    
    def get_recent_events(self, topic: Optional[str] = None, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent events (for demo)"""
        events = self.events
        if topic:
            events = [e for e in events if e["topic"] == topic]
        return events[-limit:]


class FeatureStore(ABC):
    """Feature Store interface"""
    
    @abstractmethod
    def get_features(self, entity_id: str, feature_names: List[str]) -> Dict[str, Any]:
        """Retrieve features for an entity"""
        pass
    
    @abstractmethod
    def write_features(self, entity_id: str, features: Dict[str, Any]):
        """Write features for an entity"""
        pass


class InMemoryFeatureStore(FeatureStore):
    """In-memory stub implementation of FeatureStore"""
    
    def __init__(self):
        self.features: Dict[str, Dict[str, Any]] = {}
    
    def get_features(self, entity_id: str, feature_names: List[str]) -> Dict[str, Any]:
        """Get features (stub)"""
        entity_features = self.features.get(entity_id, {})
        return {name: entity_features.get(name) for name in feature_names if name in entity_features}
    
    def write_features(self, entity_id: str, features: Dict[str, Any]):
        """Write features (stub)"""
        if entity_id not in self.features:
            self.features[entity_id] = {}
        self.features[entity_id].update(features)


class VectorStore(ABC):
    """Vector Store interface (Chroma/PGVector)"""
    
    @abstractmethod
    def add_documents(self, documents: List[str], embeddings: Optional[List[List[float]]] = None, metadata: Optional[List[Dict[str, Any]]] = None):
        """Add documents to vector store"""
        pass
    
    @abstractmethod
    def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Search for similar documents"""
        pass


class InMemoryVectorStore(VectorStore):
    """In-memory stub implementation of VectorStore"""
    
    def __init__(self):
        self.documents: List[Dict[str, Any]] = []
    
    def add_documents(self, documents: List[str], embeddings: Optional[List[List[float]]] = None, metadata: Optional[List[Dict[str, Any]]] = None):
        """Add documents (stub)"""
        # TODO: Implement real vector embeddings
        for i, doc in enumerate(documents):
            self.documents.append({
                "id": f"doc_{len(self.documents)}",
                "text": doc,
                "metadata": metadata[i] if metadata and i < len(metadata) else {}
            })
    
    def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Search documents (stub)"""
        # TODO: Implement real vector similarity search
        # Simple text matching for demo
        results = []
        query_lower = query.lower()
        for doc in self.documents:
            if query_lower in doc["text"].lower():
                results.append({
                    "id": doc["id"],
                    "text": doc["text"],
                    "score": 0.8,  # Mock similarity score
                    "metadata": doc["metadata"]
                })
        return results[:top_k]


class KnowledgeGraph(ABC):
    """Knowledge Graph interface"""
    
    @abstractmethod
    def add_entity(self, entity_id: str, entity_type: str, properties: Dict[str, Any]):
        """Add an entity to the graph"""
        pass
    
    @abstractmethod
    def add_relationship(self, source_id: str, target_id: str, relationship_type: str, properties: Optional[Dict[str, Any]] = None):
        """Add a relationship between entities"""
        pass
    
    @abstractmethod
    def query(self, query_pattern: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Query the knowledge graph"""
        pass


class InMemoryKnowledgeGraph(KnowledgeGraph):
    """In-memory stub implementation of KnowledgeGraph"""
    
    def __init__(self):
        self.entities: Dict[str, Dict[str, Any]] = {}
        self.relationships: List[Dict[str, Any]] = []
    
    def add_entity(self, entity_id: str, entity_type: str, properties: Dict[str, Any]):
        """Add entity (stub)"""
        self.entities[entity_id] = {
            "id": entity_id,
            "type": entity_type,
            "properties": properties
        }
    
    def add_relationship(self, source_id: str, target_id: str, relationship_type: str, properties: Optional[Dict[str, Any]] = None):
        """Add relationship (stub)"""
        self.relationships.append({
            "source": source_id,
            "target": target_id,
            "type": relationship_type,
            "properties": properties or {}
        })
    
    def query(self, query_pattern: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Query graph (stub)"""
        # TODO: Implement real graph query language
        # Simple stub: return matching entities
        results = []
        for entity_id, entity in self.entities.items():
            if query_pattern.get("type") and entity["type"] != query_pattern["type"]:
                continue
            results.append(entity)
        return results


class CaseMemory(ABC):
    """Case Memory interface"""
    
    @abstractmethod
    def store_case(self, case_id: str, case_data: Dict[str, Any]):
        """Store a case in memory"""
        pass
    
    @abstractmethod
    def retrieve_case(self, case_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a case by ID"""
        pass
    
    @abstractmethod
    def find_similar_cases(self, query: Dict[str, Any], limit: int = 5) -> List[Dict[str, Any]]:
        """Find similar cases"""
        pass


class InMemoryCaseMemory(CaseMemory):
    """In-memory stub implementation of CaseMemory"""
    
    def __init__(self):
        self.cases: Dict[str, Dict[str, Any]] = {}
    
    def store_case(self, case_id: str, case_data: Dict[str, Any]):
        """Store case (stub)"""
        self.cases[case_id] = {
            "case_id": case_id,
            "data": case_data,
            "timestamp": datetime.now().isoformat()
        }
    
    def retrieve_case(self, case_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve case (stub)"""
        return self.cases.get(case_id)
    
    def find_similar_cases(self, query: Dict[str, Any], limit: int = 5) -> List[Dict[str, Any]]:
        """Find similar cases (stub)"""
        # TODO: Implement real similarity search
        # Return recent cases as mock
        all_cases = list(self.cases.values())
        return all_cases[-limit:]


class SemanticLayer:
    """Semantic Layer + Identity / Preference / Reference Graph interfaces"""
    
    def __init__(self):
        self.identities: Dict[str, Dict[str, Any]] = {}
        self.preferences: Dict[str, Dict[str, Any]] = {}
        self.references: Dict[str, Dict[str, Any]] = {}
    
    def get_identity(self, entity_id: str) -> Optional[Dict[str, Any]]:
        """Get identity information"""
        return self.identities.get(entity_id)
    
    def get_preferences(self, entity_id: str) -> Optional[Dict[str, Any]]:
        """Get preferences"""
        return self.preferences.get(entity_id)
    
    def get_reference(self, ref_id: str) -> Optional[Dict[str, Any]]:
        """Get reference data"""
        return self.references.get(ref_id)
    
    def update_identity(self, entity_id: str, identity_data: Dict[str, Any]):
        """Update identity"""
        self.identities[entity_id] = identity_data
    
    def update_preferences(self, entity_id: str, preferences_data: Dict[str, Any]):
        """Update preferences"""
        self.preferences[entity_id] = preferences_data


class SecurityAudit:
    """Security & Audit hooks"""
    
    def __init__(self):
        self.audit_log: List[Dict[str, Any]] = []
    
    def log_agent_call(self, agent_id: str, action: str, context: Dict[str, Any], user_id: Optional[str] = None):
        """Log an agent call for audit"""
        audit_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent_id": agent_id,
            "action": action,
            "context": context,
            "user_id": user_id
        }
        self.audit_log.append(audit_entry)
        # TODO: Send to external audit system
    
    def check_permission(self, user_id: str, resource: str, action: str) -> bool:
        """Check if user has permission"""
        # TODO: Implement real permission checking
        return True
    
    def get_audit_trail(self, agent_id: Optional[str] = None, limit: int = 100) -> List[Dict[str, Any]]:
        """Get audit trail"""
        entries = self.audit_log
        if agent_id:
            entries = [e for e in entries if e["agent_id"] == agent_id]
        return entries[-limit:]

