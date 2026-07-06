"""AI Harness - Core components: Planner, Router, Executor"""

from typing import List, Dict, Optional, Tuple
import json
from skills import skill_registry, emergency_detector_skill
from guardrails import input_guardrail, output_guardrail, pii_guardrail
from memory import memory
from llm.provider import get_llm_provider
import config


class Planner:
    """Plans which skills and resources are needed for a query"""
    
    def plan(self, user_input: str) -> Dict:
        """
        Analyze user input and plan response strategy
        Returns dict with planned skills and context
        """
        plan = {
            "skills": [],
            "needs_knowledge": False,
            "needs_first_aid": False,
            "emergency_level": 0,
            "reasoning": []
        }
        
        # Check for emergency
        emergency_result = emergency_detector_skill(user_input)
        if emergency_result.get("is_emergency"):
            plan["emergency_level"] = emergency_result.get("severity_score", 0)
            plan["skills"].append("emergency_detector")
            plan["reasoning"].append(f"Emergency detected: {emergency_result.get('reason')}")
        
        # Check for BMI calculation
        if self._contains_bmi_request(user_input):
            plan["skills"].append("bmi_calculator")
            plan["reasoning"].append("User requesting BMI calculation")
        
        # Check for symptom information
        if self._contains_symptom_query(user_input):
            plan["skills"].append("symptom_checker")
            plan["needs_knowledge"] = True
            plan["reasoning"].append("User describing symptoms - need symptom checker and knowledge base")
        
        # Check for first aid
        if self._contains_first_aid_request(user_input):
            plan["skills"].append("first_aid_lookup")
            plan["needs_first_aid"] = True
            plan["reasoning"].append("User requesting first aid information")
        
        # Default to general knowledge lookup if no specific skill matched
        if not plan["skills"]:
            plan["needs_knowledge"] = True
            plan["skills"].append("knowledge_lookup")
            plan["reasoning"].append("General health question - using knowledge base")
        
        return plan
    
    def _contains_bmi_request(self, text: str) -> bool:
        """Check if user is asking about BMI"""
        bmi_keywords = ["bmi", "body mass index", "weight", "height"]
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in bmi_keywords)
    
    def _contains_symptom_query(self, text: str) -> bool:
        """Check if user is describing symptoms"""
        symptom_keywords = [
            "pain", "hurt", "ache", "fever", "cough", "bleeding",
            "dizzy", "weak", "tired", "nausea", "itch", "rash",
            "symptom", "sick", "ill", "have", "experiencing"
        ]
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in symptom_keywords)
    
    def _contains_first_aid_request(self, text: str) -> bool:
        """Check if user is asking about first aid"""
        first_aid_keywords = ["first aid", "cpr", "choking", "bleeding", "burn", "broken", "fracture"]
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in first_aid_keywords)


class Executor:
    """Executes planned skills and gathers context"""
    
    def execute(self, plan: Dict, user_input: str) -> Dict:
        """Execute skills from the plan"""
        execution_result = {
            "skills_executed": [],
            "skill_outputs": [],
            "combined_context": ""
        }
        
        for skill_name in plan.get("skills", []):
            skill_func = skill_registry.get(skill_name)
            
            if not skill_func:
                continue
            
            # Parse skill and execute
            if skill_name == "symptom_checker":
                result = skill_func(user_input)
            elif skill_name == "bmi_calculator":
                # Parse weight and height from input
                w, h = self._parse_bmi_input(user_input)
                if w and h:
                    result = skill_func(w, h)
                else:
                    result = {"error": "Could not parse weight and height"}
            elif skill_name == "emergency_detector":
                result = skill_func(user_input)
            elif skill_name in ["knowledge_lookup", "first_aid_lookup"]:
                result = skill_func(user_input)
            else:
                continue
            
            execution_result["skills_executed"].append(skill_name)
            execution_result["skill_outputs"].append(result)
        
        # Combine context
        execution_result["combined_context"] = self._build_context(
            plan, execution_result["skill_outputs"]
        )
        
        return execution_result
    
    def _parse_bmi_input(self, text: str) -> Tuple[Optional[float], Optional[float]]:
        """Extract weight and height from text"""
        import re
        
        # Look for weight (kg or lbs)
        weight_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:kg|lbs?|pounds?|kilograms?)', text.lower())
        weight = float(weight_match.group(1)) if weight_match else None
        
        # If lbs, convert to kg
        if weight and "lbs" in text.lower():
            weight = weight * 0.453592
        
        # Look for height (cm, m, ft, in)
        height_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:m|cm|feet?|ft|inches?|in)', text.lower())
        height = float(height_match.group(1)) if height_match else None
        
        # Convert to meters
        if height:
            if "cm" in text.lower():
                height = height / 100
            elif "ft" in text.lower() or "feet" in text.lower():
                height = height * 0.3048
            elif "in" in text.lower() or "inches" in text.lower():
                height = height * 0.0254
        
        return weight, height
    
    def _build_context(self, plan: Dict, skill_outputs: List[Dict]) -> str:
        """Combine all skill outputs into context for LLM"""
        context = "Context for LLM response:\n\n"
        
        for i, output in enumerate(skill_outputs):
            if not output:
                continue
            
            if "error" in output:
                continue
            
            # Format based on skill type
            if "skill" in output:
                if output["skill"] == "emergency_detector":
                    if output.get("is_emergency"):
                        context += f"⚠️ EMERGENCY DETECTED (Severity: {output.get('severity_score', 0):.1%})\n"
                        context += f"Reason: {output.get('reason', '')}\n\n"
                
                elif output["skill"] == "symptom_checker":
                    if output.get("found"):
                        context += f"Symptom Information for '{output.get('condition')}':\n"
                        context += f"Definition: {output.get('definition')}\n"
                        context += f"Common Causes: {', '.join(output.get('common_causes', []))}\n"
                        context += f"Home Care: {', '.join(output.get('home_care', []))}\n"
                        context += f"Warning Signs: {', '.join(output.get('warning_signs', []))}\n\n"
                
                elif output["skill"] == "bmi_calculator":
                    context += f"BMI Calculation: {output.get('bmi')} ({output.get('category')})\n\n"
                
                elif output["skill"] == "first_aid_lookup":
                    if output.get("found"):
                        context += f"First Aid: {output.get('procedure')}\n"
                        context += f"Emergency: {output.get('is_emergency')}\n"
                        context += "Steps: " + ", ".join(output.get('steps', [])) + "\n\n"
            
        return context


class Router:
    """Routes user queries through the harness pipeline"""
    
    def __init__(self):
        self.planner = Planner()
        self.executor = Executor()
        self.llm_provider = get_llm_provider()
    
    def route(self, user_input: str) -> str:
        """
        Main routing function - orchestrates the entire pipeline
        """
        
        # Step 1: Input Guard
        is_safe, reason = input_guardrail.check(user_input)
        if not is_safe:
            return f"I can't respond to that request. {reason}"
        
        # Step 2: Mask PII
        if pii_guardrail.contains_pii(user_input):
            print("[SECURITY] PII detected in input - masked for logging")
            user_input_masked = pii_guardrail.mask_pii(user_input)
        else:
            user_input_masked = user_input
        
        # Step 3: Planner
        plan = self.planner.plan(user_input)
        
        # Step 4: Executor
        execution = self.executor.execute(plan, user_input)
        
        # Step 5: Build LLM prompt
        system_message = config.SYSTEM_PROMPT
        
        # Add user profile context
        profile_context = memory.get_profile_summary()
        if profile_context:
            system_message += f"\n\n{profile_context}"
        
        # Add previous conversation
        conv_context = memory.get_conversation_context()
        if conv_context:
            system_message += f"\n\n{conv_context}"
        
        # Add skill context
        if execution["combined_context"]:
            system_message += f"\n\n{execution['combined_context']}"
        
        # Emergency escalation
        if plan.get("emergency_level", 0) > 0.5:
            system_message += "\n\n⚠️ EMERGENCY RESPONSE MODE: User may be in immediate danger. Direct to emergency services immediately."
        
        messages = [
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_input}
        ]
        
        # Step 6: Call LLM
        response = self.llm_provider.chat(messages)
        
        # Step 7: Output Guard
        is_safe, filtered_response = output_guardrail.check(response)
        
        # Step 8: Mask PII in response
        if pii_guardrail.contains_pii(filtered_response):
            filtered_response = pii_guardrail.mask_pii(filtered_response)
        
        # Step 9: Memory
        memory.add_turn("user", user_input)
        memory.add_turn("assistant", filtered_response)
        
        return filtered_response


# Global router instance
router = Router()
