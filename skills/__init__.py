"""Healthcare Skills - Specialized tools for the AI harness"""

import json
from typing import Dict, List, Optional, Tuple
import config


class SkillRegistry:
    """Registry of all available skills"""
    
    def __init__(self):
        self.skills = {}
        self._register_builtin_skills()
    
    def _register_builtin_skills(self):
        """Register all built-in skills"""
        self.register("symptom_checker", symptom_checker_skill)
        self.register("bmi_calculator", bmi_calculator_skill)
        self.register("emergency_detector", emergency_detector_skill)
        self.register("knowledge_lookup", knowledge_lookup_skill)
        self.register("first_aid_lookup", first_aid_lookup_skill)
    
    def register(self, name: str, skill_func):
        """Register a new skill"""
        self.skills[name] = skill_func
    
    def get(self, name: str):
        """Get a skill by name"""
        return self.skills.get(name)
    
    def list_skills(self) -> List[str]:
        """List all available skills"""
        return list(self.skills.keys())


# ============ SKILL FUNCTIONS ============

def symptom_checker_skill(symptom: str) -> Dict:
    """
    Analyzes symptoms and returns contextual information
    """
    symptom_lower = symptom.lower()
    
    # Load knowledge base
    try:
        with open(config.KNOWLEDGE_BASE_PATH, 'r') as f:
            knowledge = json.load(f)
    except FileNotFoundError:
        return {"error": "Knowledge base not found"}
    
    # Check for exact match or partial match
    for condition, info in knowledge.items():
        if condition.lower() in symptom_lower or symptom_lower in condition.lower():
            return {
                "skill": "symptom_checker",
                "symptom": symptom,
                "found": True,
                "condition": condition,
                "definition": info.get("definition", ""),
                "common_causes": info.get("common_causes", []),
                "home_care": info.get("home_care", []),
                "warning_signs": info.get("warning_signs", [])
            }
    
    return {
        "skill": "symptom_checker",
        "symptom": symptom,
        "found": False,
        "message": f"No specific information found for '{symptom}'. Please describe more details."
    }


def bmi_calculator_skill(weight_kg: float, height_m: float) -> Dict:
    """
    Calculates BMI and provides health category
    """
    try:
        weight_kg = float(weight_kg)
        height_m = float(height_m)
        
        if weight_kg <= 0 or height_m <= 0:
            return {"error": "Invalid weight or height"}
        
        bmi = weight_kg / (height_m ** 2)
        
        if bmi < 18.5:
            category = "Underweight"
        elif bmi < 25:
            category = "Normal weight"
        elif bmi < 30:
            category = "Overweight"
        else:
            category = "Obese"
        
        return {
            "skill": "bmi_calculator",
            "bmi": round(bmi, 1),
            "category": category,
            "weight_kg": weight_kg,
            "height_m": height_m
        }
    
    except (ValueError, TypeError):
        return {"error": "Invalid weight or height values"}


def emergency_detector_skill(text: str) -> Tuple[bool, str, float]:
    """
    Detects emergency keywords and returns emergency score
    Returns: (is_emergency: bool, reason: str, severity: float 0-1)
    """
    text_lower = text.lower()
    emergency_score = 0.0
    matched_keywords = []
    
    for keyword in config.EMERGENCY_KEYWORDS:
        if keyword.lower() in text_lower:
            matched_keywords.append(keyword)
            emergency_score += 0.2
    
    is_emergency = emergency_score >= 0.4
    reason = f"Detected emergency keywords: {', '.join(matched_keywords)}" if matched_keywords else "No emergency detected"
    
    return {
        "skill": "emergency_detector",
        "is_emergency": is_emergency,
        "severity_score": min(emergency_score, 1.0),
        "matched_keywords": matched_keywords,
        "reason": reason
    }


def knowledge_lookup_skill(query: str) -> Dict:
    """
    Looks up information in the medical knowledge base
    """
    try:
        with open(config.KNOWLEDGE_BASE_PATH, 'r') as f:
            knowledge = json.load(f)
    except FileNotFoundError:
        return {"error": "Knowledge base not found"}
    
    query_lower = query.lower()
    results = []
    
    for condition, info in knowledge.items():
        if query_lower in condition.lower():
            results.append({
                "condition": condition,
                "definition": info.get("definition", ""),
                "common_causes": info.get("common_causes", []),
                "home_care": info.get("home_care", []),
                "warning_signs": info.get("warning_signs", [])
            })
    
    return {
        "skill": "knowledge_lookup",
        "query": query,
        "results": results,
        "found": len(results) > 0
    }


def first_aid_lookup_skill(procedure: str) -> Dict:
    """
    Looks up first aid procedures
    """
    try:
        with open(config.FIRST_AID_PATH, 'r') as f:
            first_aid = json.load(f)
    except FileNotFoundError:
        return {"error": "First aid database not found"}
    
    procedure_lower = procedure.lower()
    
    for procedure_name, info in first_aid.items():
        if procedure_lower in procedure_name.lower():
            return {
                "skill": "first_aid_lookup",
                "procedure": procedure_name,
                "steps": info.get("steps", []),
                "is_emergency": info.get("emergency", False),
                "found": True
            }
    
    return {
        "skill": "first_aid_lookup",
        "procedure": procedure,
        "found": False,
        "message": f"First aid procedure for '{procedure}' not found"
    }


# Global skill registry
skill_registry = SkillRegistry()
