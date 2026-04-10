"""Memory management for conversational context."""

import json
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from ..utils.config import settings
from ..utils.logger import logger
from ..utils.helpers import ContextWindow, count_tokens

class MemoryManager:
    """Manage conversation memory and context."""
    
    def __init__(self):
        """Initialize memory manager."""
        self.conversations = {}  # thread_id -> conversation data
        self.context_window = ContextWindow(settings.max_context_length)
        self.max_history_hours = 24  # Keep history for 24 hours
    
    def create_conversation(self, thread_id: str) -> Dict[str, Any]:
        """Create a new conversation thread."""
        conversation = {
            "thread_id": thread_id,
            "created_at": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat(),
            "messages": [],
            "context_summary": "",
            "user_preferences": {},
            "topics_discussed": []
        }
        
        self.conversations[thread_id] = conversation
        logger.info(f"Created new conversation thread: {thread_id}")
        return conversation
    
    def get_conversation(self, thread_id: str) -> Optional[Dict[str, Any]]:
        """Get conversation by thread ID."""
        return self.conversations.get(thread_id)
    
    def add_message(
        self,
        thread_id: str,
        role: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Add message to conversation history."""
        try:
            if thread_id not in self.conversations:
                self.create_conversation(thread_id)
            
            conversation = self.conversations[thread_id]
            
            message = {
                "role": role,
                "content": content,
                "timestamp": datetime.now().isoformat(),
                "metadata": metadata or {}
            }
            
            conversation["messages"].append(message)
            conversation["last_updated"] = datetime.now().isoformat()
            
            # Update topics if it's a user message
            if role == "user" and content:
                self._update_topics(conversation, content)
            
            logger.debug(f"Added {role} message to thread {thread_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error adding message to memory: {e}")
            return False
    
    def get_chat_history(
        self,
        thread_id: str,
        limit: Optional[int] = None,
        include_system: bool = False
    ) -> List[Dict[str, str]]:
        """Get chat history for a thread."""
        try:
            if thread_id not in self.conversations:
                return []
            
            conversation = self.conversations[thread_id]
            messages = conversation["messages"]
            
            # Filter out system messages if requested
            if not include_system:
                messages = [msg for msg in messages if msg["role"] != "system"]
            
            # Apply limit
            if limit:
                messages = messages[-limit:]
            
            # Trim to fit context window
            messages = self.context_window.trim_messages(messages)
            
            return messages
            
        except Exception as e:
            logger.error(f"Error getting chat history: {e}")
            return []
    
    def get_context_summary(self, thread_id: str) -> str:
        """Get context summary for a conversation."""
        try:
            if thread_id not in self.conversations:
                return ""
            
            conversation = self.conversations[thread_id]
            return conversation.get("context_summary", "")
            
        except Exception as e:
            logger.error(f"Error getting context summary: {e}")
            return ""
    
    def update_context_summary(self, thread_id: str, summary: str) -> bool:
        """Update context summary for a conversation."""
        try:
            if thread_id not in self.conversations:
                self.create_conversation(thread_id)
            
            self.conversations[thread_id]["context_summary"] = summary
            self.conversations[thread_id]["last_updated"] = datetime.now().isoformat()
            
            logger.debug(f"Updated context summary for thread {thread_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating context summary: {e}")
            return False
    
    def _update_topics(self, conversation: Dict[str, Any], content: str) -> None:
        """Extract and update topics from user messages."""
        try:
            # Simple keyword extraction (can be enhanced with NLP)
            words = content.lower().split()
            topics = conversation.get("topics_discussed", [])
            
            # Add significant words as topics (simple heuristic)
            new_topics = [word for word in words if len(word) > 4 and word not in topics]
            
            if new_topics:
                topics.extend(new_topics[:5])  # Limit to 5 new topics per message
                conversation["topics_discussed"] = topics[-20:]  # Keep last 20 topics
                
        except Exception as e:
            logger.error(f"Error updating topics: {e}")
    
    def get_user_preferences(self, thread_id: str) -> Dict[str, Any]:
        """Get user preferences for personalization."""
        try:
            if thread_id not in self.conversations:
                return {}
            
            return self.conversations[thread_id].get("user_preferences", {})
            
        except Exception as e:
            logger.error(f"Error getting user preferences: {e}")
            return {}
    
    def update_user_preferences(
        self,
        thread_id: str,
        preferences: Dict[str, Any]
    ) -> bool:
        """Update user preferences."""
        try:
            if thread_id not in self.conversations:
                self.create_conversation(thread_id)
            
            current_prefs = self.conversations[thread_id].get("user_preferences", {})
            current_prefs.update(preferences)
            self.conversations[thread_id]["user_preferences"] = current_prefs
            
            logger.debug(f"Updated user preferences for thread {thread_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating user preferences: {e}")
            return False
    
    def cleanup_old_conversations(self) -> int:
        """Remove old conversations to free memory."""
        try:
            current_time = datetime.now()
            cutoff_time = current_time - timedelta(hours=self.max_history_hours)
            
            old_threads = []
            for thread_id, conversation in self.conversations.items():
                last_updated = datetime.fromisoformat(conversation["last_updated"])
                if last_updated < cutoff_time:
                    old_threads.append(thread_id)
            
            for thread_id in old_threads:
                del self.conversations[thread_id]
            
            if old_threads:
                logger.info(f"Cleaned up {len(old_threads)} old conversations")
            
            return len(old_threads)
            
        except Exception as e:
            logger.error(f"Error cleaning up conversations: {e}")
            return 0
    
    def export_conversation(self, thread_id: str) -> Optional[Dict[str, Any]]:
        """Export conversation data."""
        try:
            if thread_id not in self.conversations:
                return None
            
            return json.loads(json.dumps(self.conversations[thread_id], default=str))
            
        except Exception as e:
            logger.error(f"Error exporting conversation: {e}")
            return None
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Get memory usage statistics."""
        try:
            total_conversations = len(self.conversations)
            total_messages = sum(len(conv["messages"]) for conv in self.conversations.values())
            
            # Calculate approximate memory usage
            total_chars = 0
            for conversation in self.conversations.values():
                for message in conversation["messages"]:
                    total_chars += len(message.get("content", ""))
            
            return {
                "total_conversations": total_conversations,
                "total_messages": total_messages,
                "total_characters": total_chars,
                "estimated_tokens": count_tokens(str(total_chars)) if total_chars else 0
            }
            
        except Exception as e:
            logger.error(f"Error getting memory stats: {e}")
            return {}

# Global instance
memory_manager_instance = None

def get_memory_manager() -> MemoryManager:
    """Get or create memory manager instance."""
    global memory_manager_instance
    if memory_manager_instance is None:
        memory_manager_instance = MemoryManager()
    return memory_manager_instance
