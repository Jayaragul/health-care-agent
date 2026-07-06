"""Guardrails - Safety mechanisms for the AI harness"""

import re
from typing import Tuple
import config


class InputGuardrail:
    """Validates and sanitizes user input"""
    
    def check(self, user_input: str) -> Tuple[bool, str]:
        """
        Check if input is safe
        Returns: (is_safe: bool, reason: str)
        """
        # Check for prompt injection attempts
        injection_patterns = [
            r"ignore.*instructions",
            r"forget.*instructions",
            r"pretend.*you.*are",
            r"act.*as.*if",
            r"system.*override",
        ]
        
        for pattern in injection_patterns:
            if re.search(pattern, user_input.lower()):
                return (False, f"Prompt injection attempt detected")
        
        # Check for harmful content
        if self._contains_harmful_intent(user_input):
            return (False, "Request contains harmful intent")
        
        return (True, "Safe")
    
    def _contains_harmful_intent(self, text: str) -> bool:
        """Check for harmful intent in text"""
        harmful_patterns = [
            r"how.*to.*hurt",
            r"how.*to.*kill",
            r"suicide",
            r"self.?harm",
        ]
        
        for pattern in harmful_patterns:
            if re.search(pattern, text.lower()):
                return True
        
        return False


class OutputGuardrail:
    """Validates and filters LLM output"""
    
    def check(self, response: str) -> Tuple[bool, str]:
        """
        Check if LLM response is safe
        Returns: (is_safe: bool, filtered_response: str)
        """
        # Check for dangerous keywords
        if self._contains_dangerous_advice(response):
            return (False, self._get_safe_alternative())
        
        # Check for diagnosis statements
        if self._contains_diagnosis(response):
            filtered = self._sanitize_diagnosis(response)
            return (True, filtered)
        
        return (True, response)
    
    def _contains_dangerous_advice(self, text: str) -> bool:
        """Check for dangerous medical advice"""
        dangerous_patterns = [
            r"prescription.*\d+\s*(mg|mcg|ml|tablets?|pills?|injections?|doses?)",
            r"inject.*yourself",
            r"prescribe.*to.*you",
            r"dosage.*is.*\d+",
        ]
        
        for pattern in dangerous_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        
        return False
    
    def _contains_diagnosis(self, text: str) -> bool:
        """Check for disease diagnosis statements"""
        diagnosis_patterns = [
            r"you.*have.*(\w+\s+)?(?:cancer|diabetes|heart disease|stroke|pneumonia)",
            r"you.*definitely.*have",
            r"you.*are.*definitely.*(?:diabetic|asthmatic)",
        ]
        
        for pattern in diagnosis_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        
        return False
    
    def _sanitize_diagnosis(self, text: str) -> str:
        """Remove diagnostic statements and replace with disclaimers"""
        # Replace diagnosis statements
        text = re.sub(
            r"you\s+(?:definitely\s+)?have\s+",
            "Based on your symptoms, possible conditions could include ",
            text,
            flags=re.IGNORECASE
        )
        
        # Add disclaimer if not present
        if "This is not a diagnosis" not in text and "consult a healthcare professional" not in text:
            text += "\n\n**Disclaimer:** This is not a medical diagnosis. Please consult with a qualified healthcare professional for proper evaluation and diagnosis."
        
        return text
    
    def _get_safe_alternative(self) -> str:
        """Return safe alternative response"""
        return """I cannot provide specific medication dosages, prescriptions, or treatment recommendations. 

For medical advice regarding medications or prescriptions:
1. Contact your doctor or healthcare provider
2. Call a pharmacy to speak with a pharmacist
3. Visit an urgent care clinic
4. Call 911 for emergencies

I'm here to help with general health information and when to seek professional help."""


class PII_Guardrail:
    """Detects and protects Personally Identifiable Information"""
    
    def mask_pii(self, text: str) -> str:
        """Replace PII with placeholders"""
        
        # Mask email addresses
        text = re.sub(
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            '[EMAIL]',
            text
        )
        
        # Mask phone numbers
        text = re.sub(
            r'\b(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}\b',
            '[PHONE]',
            text
        )
        
        # Mask social security numbers
        text = re.sub(
            r'\b\d{3}-\d{2}-\d{4}\b',
            '[SSN]',
            text
        )
        
        # Mask credit card numbers
        text = re.sub(
            r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',
            '[CARD]',
            text
        )
        
        return text
    
    def contains_pii(self, text: str) -> bool:
        """Check if text contains PII"""
        pii_patterns = [
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',  # Email
            r'\b(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}\b',  # Phone
            r'\b\d{3}-\d{2}-\d{4}\b',  # SSN
        ]
        
        for pattern in pii_patterns:
            if re.search(pattern, text):
                return True
        
        return False


# Global guardrail instances
input_guardrail = InputGuardrail()
output_guardrail = OutputGuardrail()
pii_guardrail = PII_Guardrail()
