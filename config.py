"""Configuration for Healthcare AI Assistant"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# LLM Configuration
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openrouter")  # Options: "openrouter", "ollama"
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")  # Set via environment variable

# Model routing configuration
MODEL_ROUTING = {
    "default": "~openai/gpt-latest",
    "reasoning": "deepseek/deepseek-r1",  # For complex medical reasoning
    "fast": "qwen/qwen-32b-instruct",     # Fast, cost-effective
    "best": "claude/claude-sonnet-4",     # Best overall performance
}

# Fallback models in order of preference
FALLBACK_MODELS = [
    "~openai/gpt-latest",
    "deepseek/deepseek-r1",
    "qwen/qwen-32b-instruct",
]

# LLM Parameters
MAX_TOKENS = 800
TEMPERATURE = 0.7
TOP_P = 0.9

# Safety configuration
ENABLE_GUARDRAILS = True
DANGEROUS_KEYWORDS = [
    "prescribe", "dosage", "inject", "surgery",
    "diagnosis", "diagnosed", "disease",
    "drug", "medication", "antidepressant"
]

EMERGENCY_KEYWORDS = [
    "chest pain", "difficulty breathing", "unconscious",
    "severe bleeding", "stroke", "poisoning", "overdose",
    "choking", "severe allergic", "broken bone", "head injury"
]

# Knowledge base paths
KNOWLEDGE_BASE_PATH = "knowledge/medical.json"
FIRST_AID_PATH = "knowledge/first_aid.json"

# Memory configuration
ENABLE_MEMORY = True
MEMORY_PATH = "memory/conversations.json"
MAX_MEMORY_TURNS = 20

# System prompt
SYSTEM_PROMPT = """You are a healthcare AI assistant created to help users understand basic health information.

CRITICAL RULES:
1. NEVER prescribe medications or provide dosages
2. NEVER diagnose diseases or conditions
3. NEVER provide surgery or treatment recommendations
4. ALWAYS recommend consulting a healthcare professional for serious concerns
5. ALWAYS direct users to emergency services if there are signs of emergency

Your role is to:
- Help understand symptoms and their common causes
- Provide general health information
- Suggest basic self-care measures
- Identify emergency warning signs
- Calculate BMI and provide general wellness information
- Know when to escalate to medical professionals

If unsure, always recommend professional medical consultation.
"""

# API Configuration
API_HOST = "0.0.0.0"
API_PORT = 8000
DEBUG = True
