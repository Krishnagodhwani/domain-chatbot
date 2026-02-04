# 🤖 Domain-Specific AI Chatbot

A production-ready, LLM-powered chatbot that answers questions **only** from a selected domain. Built with Python, Groq API (Llama 3.3 70B), and clean OOP architecture. Features both CLI and modern Streamlit web interface.

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://streamlit.io)

---

## 📋 Table of Contents

- [Features](#features)
- [How It Works](#how-it-works)
- [Project Structure](#project-structure)
- [Quick Start](#quick-start)
- [Usage](#usage)
- [Domain Configuration](#domain-configuration)
- [API Reference](#api-reference)
- [Testing](#testing)
- [Future Improvements](#future-improvements)

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🔒 **Domain Restriction** | Validates queries before answering - no hallucination outside domain |
| 🧠 **Hybrid Validation** | Fast keyword matching + LLM semantic analysis |
| 💬 **Conversation Memory** | Maintains context across conversation turns |
| 🌐 **Dual Interface** | Modern Streamlit web UI + traditional CLI |
| ⚡ **Fast Responses** | Powered by Groq's ultra-fast inference (10x faster) |
| 🆓 **Free Tier** | 14,400 requests/day, 70K tokens/minute |
| 📊 **Confidence Scoring** | Transparency in domain matching decisions |
| 🔧 **Multi-Domain Support** | AI, Finance, Medical, Law - easily extensible |
| 🎨 **Clean Architecture** | SOLID principles, modular design |
| 📝 **Rich Logging** | Colored logs with configurable levels |
| ✅ **Unit Tested** | Comprehensive test coverage |

---

## 🧠 How It Works

### Domain Validation Pipeline
User Query
↓
[DomainGuard] ──→ Keyword Check (Fast)
↓
├─→ Clear Match ──→ ✅ Accept
├─→ Clear Reject ──→ ❌ Reject
└─→ Uncertain ──→ [LLM Validation]
↓
Hybrid Decision
Copy

### LLM Provider: Groq

This project uses **Groq API** with **Llama 3.3 70B** model:
- ⚡ **Lightning fast**: 10x faster than standard APIs
- 🆓 **Generous free tier**: 14,400 requests/day
- 🧠 **High quality**: State-of-the-art open source model
- 🔒 **Privacy focused**: Your data isn't used for training

### Rejection Flow
User: "What's the weather today?"
↓
DomainGuard: No AI keywords found
↓
Response: "⚠️ I am a domain-specific assistant and can only
answer questions related to Artificial Intelligence."
Copy

---

## 📂 Project Structure
domain_chatbot/
│
├── app.py                    # Entry point - CLI interface
├── streamlit_app.py          # Streamlit web interface
├── config/
│   ├── init.py
│   └── settings.py           # API keys, model config, domains
│
├── core/
│   ├── init.py
│   ├── chatbot.py            # Main Chatbot class (orchestrator)
│   ├── domain_guard.py       # Domain validation logic
│   └── prompt_engine.py      # System & user prompts
│
├── llm/
│   ├── init.py
│   ├── gemini_client.py      # Gemini API wrapper (legacy)
│   └── groq_client.py        # Groq API wrapper (active)
│
├── utils/
│   ├── init.py
│   ├── logger.py             # Logging utilities
│   └── helpers.py            # Common helpers, conversation memory
│
├── tests/
│   ├── init.py
│   └── test_domain_guard.py  # Unit tests
│
├── .env                      # API keys (gitignored)
├── .env.example              # Example environment file
├── .gitignore                # Git ignore rules
├── requirements.txt          # Python dependencies
└── README.md                 # This file
Copy

---

## 🚀 Quick Start

### 1. Clone and Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/domain-chatbot.git
cd domain-chatbot

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (macOS/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
2. Configure API Key
bash
Copy
# Copy example environment file
cp .env.example .env

# Edit .env and add your Groq API key
# Get your free API key from: https://console.groq.com/keys
Your .env file should look like:
env
Copy
# Groq API (Recommended - Free tier: 14,400 requests/day)
GROQ_API_KEY=gsk_your_actual_groq_key_here
GROQ_MODEL=llama-3.3-70b-versatile
GROQ_TEMPERATURE=0.7
GROQ_MAX_TOKENS=2048

# Optional: Gemini (legacy support)
# GEMINI_API_KEY=your_gemini_key_here
# GEMINI_MODEL=gemini-2.0-flash

# General settings
MAX_CONVERSATION_HISTORY=5
LOG_LEVEL=INFO
3. Verify Setup
bash
Copy
# Check API connectivity
python app.py --check
Expected output:
Copy
🔍 Checking Groq API connectivity...

✅ Groq API is accessible!
   Model: llama-3.3-70b-versatile
   Domain: Artificial Intelligence
4. Run the Chatbot
Web Interface (Recommended):
bash
Copy
streamlit run streamlit_app.py
CLI Interface:
bash
Copy
# Interactive mode (default: AI domain)
python app.py

# Or with a specific domain
python app.py --domain finance
💻 Usage
Web Interface (Streamlit)
bash
Copy
streamlit run streamlit_app.py
Opens at http://localhost:8501
Features:
💬 ChatGPT-like interface
📚 Sidebar domain selector (AI, Finance, Medical, Law)
🟢🟡🔴 Color-coded confidence indicators
⚠️ Out-of-domain warnings
🗑️ Clear chat history
📊 Real-time status check
CLI Interface
Interactive Mode:
bash
Copy
$ python app.py

============================================================
👋 Welcome to the Artificial Intelligence Assistant!

I'm a specialized AI assistant focused exclusively on Artificial Intelligence.

Type `help` to see example questions and commands.

How can I help you today?
============================================================

You: What is machine learning?

🤖 Assistant:
Machine learning is a subset of artificial intelligence that enables
systems to learn and improve from experience without being explicitly
programmed...

You: What's the weather today?

🤖 Assistant:
⚠️ I am a domain-specific assistant and can only answer questions
related to Artificial Intelligence...
Single Query Mode:
bash
Copy
$ python app.py --single "Explain neural networks"

📝 Query: Explain neural networks

🤖 Response:
Neural networks are computing systems inspired by biological neural
networks that constitute animal brains...

📊 Validation:
   Valid: ✅
   Method: keyword
   Confidence: 0.95
Available Commands:
Table
Copy
Command	Description
help	Show domain info and example questions
clear	Clear conversation history
domain	Show current domain information
history	Show conversation history
status	Show chatbot status
quit / exit	End conversation
Command Line Options:
bash
Copy
# List all available domains
python app.py --list-domains

# Check API connectivity
python app.py --check

# Use specific domain
python app.py --domain medical

# Single query
python app.py --domain law --single "What is contract law?"

# Verbose logging
python app.py --verbose
🔧 Domain Configuration
Predefined Domains
Table
Copy
Domain Key	Name	Keywords
artificial_intelligence	Artificial Intelligence	80+ terms (ML, DL, NLP, CV, etc.)
finance	Finance	stocks, bonds, trading, investment, etc.
medical	Medicine	disease, diagnosis, treatment, anatomy, etc.
law	Law	legal, contract, litigation, IP, etc.
Switching Domains
In Streamlit:
Use the sidebar dropdown to instantly switch domains.
In CLI:
Python
Copy
from core.chatbot import Chatbot

# Initialize with specific domain
chatbot = Chatbot(domain_name="finance")

# Or switch at runtime
chatbot.switch_domain("medical")
Creating Custom Domains
Python
Copy
from config.settings import DomainConfig, ChatbotConfig, load_config

# Define custom domain
my_domain = DomainConfig(
    name="Blockchain",
    keywords=(
        "blockchain", "bitcoin", "ethereum", "crypto",
        "smart contract", "defi", "nft", "mining",
        "consensus", "proof of work", "proof of stake"
    ),
    description="""
    Blockchain technology encompasses distributed ledger systems,
    cryptocurrencies, smart contracts, and decentralized applications.
    """
)

# Use custom domain
config = ChatbotConfig(
    groq=load_config().groq,
    domain=my_domain
)

chatbot = Chatbot(config)
📚 API Reference
Chatbot Class
Python
Copy
from core.chatbot import Chatbot

# Initialize
chatbot = Chatbot()  # Default AI domain
chatbot = Chatbot(domain_name="finance")  # Specific domain

# Simple chat
response = chatbot.chat("What is deep learning?")
print(response)

# Process with metadata
result = chatbot.process_query("Explain CNNs")
print(result["response"])       # The answer
print(result["is_domain_valid"]) # True/False
print(result["confidence"])      # 0.0 to 1.0
print(result["method"])          # "keyword", "semantic", or "hybrid"

# Interactive session
chatbot.start_interactive_session()

# Manage history
chatbot.clear_history()
history = chatbot.get_conversation_history()

# Switch domains
chatbot.switch_domain("medical")
GroqClient Class
Python
Copy
from llm.groq_client import GroqClient
from config.settings import load_config

config = load_config()
client = GroqClient(config.groq)

# Generate text
response = client.generate("Explain AI in one sentence")

# Chat
messages = [
    {"role": "system", "content": "You are an AI expert."},
    {"role": "user", "content": "What is ML?"}
]
response = client.chat(messages)

# Check availability
if client.is_available():
    print("API is ready!")
DomainGuard Class
Python
Copy
from core.domain_guard import DomainGuard
from config.settings import load_config

config = load_config()
guard = DomainGuard(config.domain)

# Validate query
result = guard.validate("What is Python?", llm_client)

print(result.is_valid)   # True/False
print(result.confidence) # 0.0 to 1.0
print(result.reason)     # Explanation
🧪 Testing
Run Unit Tests
bash
Copy
# Run all tests
python -m pytest tests/

# Run with coverage
python -m pytest tests/ --cov=core --cov=llm --cov=utils

# Run specific test file
python tests/test_domain_guard.py

# Verbose output
python -m pytest tests/ -v
Test Coverage
Table
Copy
Module	Coverage
DomainGuard	✅ Keyword matching, LLM validation, edge cases
DomainConfig	✅ Multiple domains, custom domains
Integration	✅ End-to-end query processing
🔐 Security
✅ API keys loaded from .env file
✅ .env is gitignored - never commit secrets
✅ No hardcoded credentials
✅ Input sanitization
✅ Safety settings for LLM responses
🛠️ Development
Code Style
bash
Copy
# Format with black
black .

# Lint with flake8
flake8 .

# Type check with mypy
mypy .
Project Architecture
Copy
┌─────────────────────────────────────────────────────────┐
│                    Interfaces                           │
│  ┌──────────────┐  ┌──────────────┐                    │
│  │   Streamlit  │  │     CLI      │                    │
│  │  (Web UI)    │  │   (app.py)   │                    │
│  └──────┬───────┘  └──────┬───────┘                    │
└─────────┼─────────────────┼─────────────────────────────┘
          │                 │
┌─────────▼─────────────────▼─────────────────────────────┐
│                   Chatbot                               │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐ │
│  │ DomainGuard │  │ PromptEngine│  │  Conversation   │ │
│  │  (Validate) │  │  (Prompts)  │  │    Memory       │ │
│  └──────┬──────┘  └─────────────┘  └─────────────────┘ │
│         │                                               │
│  ┌──────▼────────────────────────────────────────────┐  │
│  │              GroqClient                            │  │
│  │         (Llama 3.3 70B via Groq API)               │  │
│  └────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
🚀 Future Improvements
[x] Web Interface - ✅ Streamlit UI implemented
[ ] Vector Database - RAG for domain knowledge
[ ] Fine-tuning - Domain-specific model training
[ ] Multi-language - Support for non-English queries
[ ] Voice Interface - Speech-to-text integration
[ ] Analytics - Query logging and insights
[ ] Caching - Response caching for common queries
[ ] Rate Limiting - API usage management
[ ] A/B Testing - Compare different prompts/models
📄 License
This project is licensed under the MIT License - see the LICENSE file for details.
🙏 Acknowledgments
Groq for ultra-fast inference API
Meta for Llama 3.3 70B model
Streamlit for the web interface framework
Google Generative AI for original Gemini implementation
📞 Support
For issues, questions, or contributions:
Check the Issues page
Create a new issue with details
Submit a pull request for improvements
Happy Chatting! 🤖💬
