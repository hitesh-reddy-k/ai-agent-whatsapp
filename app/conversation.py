"""
Conversation history management for maintaining context per user.
"""
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from collections import defaultdict


class ConversationManager:
    """Manages conversation history for multiple users."""
    
    def __init__(self, max_history: int = 10, expiry_hours: int = 24):
        """
        Initialize the conversation manager.
        
        Args:
            max_history: Maximum number of messages to keep per user
            expiry_hours: Hours after which conversation expires
        """
        self.max_history = max_history
        self.expiry_hours = expiry_hours
        self.conversations: Dict[str, List[dict]] = defaultdict(list)
        self.last_activity: Dict[str, datetime] = {}
    
    def add_message(self, user_id: str, role: str, content: str) -> None:
        """
        Add a message to the user's conversation history.
        
        Args:
            user_id: The user's identifier (phone number)
            role: 'user' or 'assistant'
            content: The message content
        """
        # Check if conversation expired
        self._cleanup_expired(user_id)
        
        self.conversations[user_id].append({
            "role": role,
            "content": content
        })
        
        # Keep only last N messages
        if len(self.conversations[user_id]) > self.max_history:
            self.conversations[user_id] = self.conversations[user_id][-self.max_history:]
        
        self.last_activity[user_id] = datetime.now()
    
    def get_history(self, user_id: str) -> List[dict]:
        """
        Get the conversation history for a user.
        
        Args:
            user_id: The user's identifier
            
        Returns:
            List of message dictionaries
        """
        self._cleanup_expired(user_id)
        return self.conversations.get(user_id, [])
    
    def clear_history(self, user_id: str) -> None:
        """Clear conversation history for a user."""
        if user_id in self.conversations:
            del self.conversations[user_id]
        if user_id in self.last_activity:
            del self.last_activity[user_id]
    
    def _cleanup_expired(self, user_id: str) -> None:
        """Remove expired conversation."""
        if user_id in self.last_activity:
            if datetime.now() - self.last_activity[user_id] > timedelta(hours=self.expiry_hours):
                self.clear_history(user_id)


# Global conversation manager
conversation_manager = ConversationManager()
