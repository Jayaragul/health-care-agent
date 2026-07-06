# Healthcare AI Assistant

An intelligent healthcare information assistant built with proper **AI Harness Engineering** principles.

## Architecture

This project demonstrates production-grade AI system design with clear separation of concerns:

```
                 USER
                   │
                   ▼
        ┌────────────────────┐
        │   Input Guardrail  │   Validates & sanitizes input
        └────────────────────┘
                   │
                   ▼
        ┌────────────────────┐
        │      Planner       │   Decides what skills needed
        └────────────────────┘
          │      │       │
          ▼      ▼       ▼
     Symptom   BMI   Emergency    Specialized Tools
      Skill    Skill   Skill
          │      │       │
          └──────┼───────┘
                 ▼
        Medical Knowledge Base       Retrieved Information
                 │
                 ▼
         Conversation Memory         User Context
                 │
                 ▼
          Prompt Construction
                 │
                 ▼
             LLM (OpenRouter)    Claude, GPT, DeepSeek, Qwen
                 │
                 ▼
        ┌────────────────────┐
        │  Output Guardrail  │   Prevents dangerous advice
        └────────────────────┘
```

## Key Components

### Skills (Specialized Tools)
- **symptom_checker** - Analyzes symptoms against knowledge base
- **bmi_calculator** - Calculates BMI and health category
- **emergency_detector** - Identifies potential emergencies
- **knowledge_lookup** - Retrieves medical information
- **first_aid_lookup** - Provides first aid procedures

### Guardrails (Safety Mechanisms)
- **InputGuardrail** - Detects prompt injection, harmful requests
- **OutputGuardrail** - Prevents diagnosis, prescriptions, dangerous advice
- **PII_Guardrail** - Masks emails, phone numbers, SSN, credit cards

### Harness (Orchestration)
- **Planner** - Plans response strategy based on user input
- **Executor** - Runs selected skills and gathers context
- **Router** - Main orchestrator that coordinates entire pipeline

### Knowledge Base
- `medical.json` - Symptoms, causes, home care, warning signs
- `first_aid.json` - Emergency procedures

## Installation

```bash
pip install -r requirements.txt
```

## Configuration

### Environment Variables

Create a `.env` file in the project root with your configuration:

```bash
# Copy the example file
cp .env.example .env

# Edit .env and add your OpenRouter API key
LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=your-api-key-here
```

Get your OpenRouter API key from: https://openrouter.ai/settings/keys

**Security Note:** The `.env` file is excluded from git and should never be committed to version control.

### CLI Mode
```bash
python app.py cli
```

### API Mode
```bash
python app.py
# Docs at http://localhost:8000/docs
```

## Safety

The system implements multi-layer safety:
1. Input validation and prompt injection detection
2. Context-aware skill execution
3. Output validation against dangerous medical advice
4. PII detection and masking
5. Emergency escalation detection

## Configuration

Edit `config.py` to customize LLM provider, models, and safety settings.
