"""Conversation Memory - Maintains user context"""

import json
import os
from typing import List, Dict, Optional
from datetime import datetime
import config


class ConversationMemory:
    """Manages conversation history and user profile"""
    
    def __init__(self, user_id: str = "default"):
        self.user_id = user_id
        self.conversation_history: List[Dict] = []
        self.user_profile = {
            "health_conditions": [],
            "allergies": [],
            "medications": [],
            "age_group": None,
            "notes": []
        }
        self.load()
    
    def add_turn(self, role: str, content: str):
        """Add a message to conversation history"""
        turn = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        self.conversation_history.append(turn)
        
        # Keep only recent turns
        if len(self.conversation_history) > config.MAX_MEMORY_TURNS:
            self.conversation_history = self.conversation_history[-config.MAX_MEMORY_TURNS:]
        
        self.save()
    
    def get_conversation_context(self) -> str:
        """Get conversation history as formatted string for LLM context"""
        if not self.conversation_history:
            return ""
        
        context = "Previous conversation:\n"
        for turn in self.conversation_history[-5:]:  # Last 5 turns
            role = "User" if turn["role"] == "user" else "Assistant"
            context += f"{role}: {turn['content']}\n"
        
        return context
    
    def add_health_condition(self, condition: str):
        """Record a health condition mentioned by user"""
        if condition.lower() not in [c.lower() for c in self.user_profile["health_conditions"]]:
            self.user_profile["health_conditions"].append(condition)
            self.save()
    
    def add_allergy(self, allergy: str):
        """Record an allergy mentioned by user"""
        if allergy.lower() not in [a.lower() for a in self.user_profile["allergies"]]:
            self.user_profile["allergies"].append(allergy)
            self.save()
    
    def add_medication(self, medication: str):
        """Record a medication mentioned by user"""
        if medication.lower() not in [m.lower() for m in self.user_profile["medications"]]:
            self.user_profile["medications"].append(medication)
            self.save()
    
    def get_profile_summary(self) -> str:
        """Get user profile as text for context"""
        profile = self.user_profile
        
        summary = "User Profile:\n"
        
        if profile["health_conditions"]:
            summary += f"- Known conditions: {', '.join(profile['health_conditions'])}\n"
        
        if profile["allergies"]:
            summary += f"- Allergies: {', '.join(profile['allergies'])}\n"
        
        if profile["medications"]:
            summary += f"- Current medications: {', '.join(profile['medications'])}\n"
        
        if profile["age_group"]:
            summary += f"- Age group: {profile['age_group']}\n"
        
        return summary if len(summary) > len("User Profile:\n") else ""
    
    def clear(self):
        """Clear conversation history"""
        self.conversation_history = []
        self.save()
    
    def _get_file_path(self) -> str:
        """Get path to memory file for this user"""
        os.makedirs("memory", exist_ok=True)
        return f"memory/{self.user_id}_memory.json"
    
    def save(self):
        """Save memory to file"""
        if not config.ENABLE_MEMORY:
            return
        
        data = {
            "user_id": self.user_id,
            "conversation_history": self.conversation_history,
            "user_profile": self.user_profile,
            "saved_at": datetime.now().isoformat()
        }
        
        try:
            with open(self._get_file_path(), 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving memory: {e}")
    
    def load(self):
        """Load memory from file"""
        if not config.ENABLE_MEMORY:
            return
        
        filepath = self._get_file_path()
        if not os.path.exists(filepath):
            return
        
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
                self.conversation_history = data.get("conversation_history", [])
                self.user_profile = data.get("user_profile", self.user_profile)
        except Exception as e:
            print(f"Error loading memory: {e}")


# Global memory instance
memory = ConversationMemory()
