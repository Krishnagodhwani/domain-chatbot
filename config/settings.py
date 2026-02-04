"""
Configuration settings for the Domain-Specific Chatbot.

This module handles all configuration settings including API keys,
model parameters, and domain configuration.
"""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv


# Load environment variables from .env file
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)


@dataclass(frozen=True)
class GeminiConfig:
    """
    Gemini API configuration settings.
    
    Attributes:
        api_key: Gemini API key from environment
        model_name: Gemini model to use
        temperature: Creativity parameter (0.0 to 1.0)
        max_output_tokens: Maximum response length
        top_p: Nucleus sampling parameter
        top_k: Top-k sampling parameter
    """
    api_key: str
    model_name: str = "gemini-2.0-flash"
    temperature: float = 0.7
    max_output_tokens: int = 2048
    top_p: float = 0.9
    top_k: int = 40
    
    def __post_init__(self):
        """Validate API key is present."""
        if not self.api_key:
            raise ValueError(
                "GEMINI_API_KEY not found. Please set it in your .env file. "
                "Get your API key from: https://makersuite.google.com/app/apikey "
            )


@dataclass(frozen=True)
class GroqConfig:
    """
    Groq API configuration settings.
    
    Attributes:
        api_key: Groq API key from environment
        model_name: Groq model to use
        temperature: Creativity parameter (0.0 to 1.0)
        max_output_tokens: Maximum response length
        top_p: Nucleus sampling parameter
        top_k: Not used by Groq, kept for compatibility
    """
    api_key: str
    model_name: str = "llama-3.3-70b-versatile"
    temperature: float = 0.7
    max_output_tokens: int = 2048
    top_p: float = 0.9
    top_k: int = 40  # Not used by Groq API, kept for compatibility
    
    def __post_init__(self):
        """Validate API key is present."""
        if not self.api_key:
            raise ValueError(
                "GROQ_API_KEY not found. Please set it in your .env file. "
                "Get your API key from: https://console.groq.com/keys "
            )


@dataclass(frozen=True)
class DomainConfig:
    """
    Domain-specific configuration.
    
    Attributes:
        name: The domain name (e.g., "Artificial Intelligence")
        keywords: List of keywords for quick domain checking
        description: Detailed description of the domain scope
    """
    name: str
    keywords: tuple
    description: str
    
    def __post_init__(self):
        """Ensure keywords are lowercase for case-insensitive matching."""
        object.__setattr__(
            self, 
            'keywords', 
            tuple(kw.lower() for kw in self.keywords)
        )


@dataclass(frozen=True)
class ChatbotConfig:
    """
    Main chatbot configuration container.
    
    Combines all configuration settings for the chatbot.
    """
    gemini: Optional[GeminiConfig] = None
    groq: Optional[GroqConfig] = None
    domain: DomainConfig = None
    max_conversation_history: int = 5
    log_level: str = "INFO"
    llm_provider: str = "groq"  # "gemini" or "groq"


# Predefined domain configurations
DOMAINS = {
    "artificial_intelligence": DomainConfig(
        name="Artificial Intelligence",
        keywords=(
            # Core AI concepts
            "ai", "artificial intelligence", "machine learning", "ml", "deep learning",
            "neural network", "neural networks", "nlp", "natural language processing",
            "computer vision", "cv", "reinforcement learning", "rl",
            # Algorithms & Models
            "transformer", "gpt", "llm", "large language model", "bert", "cnn", "rnn",
            "lstm", "gru", "gan", "generative adversarial network", "diffusion model",
            "support vector machine", "svm", "random forest", "decision tree",
            "clustering", "classification", "regression", "supervised learning",
            "unsupervised learning", "semi-supervised learning", "self-supervised",
            # Frameworks & Tools
            "tensorflow", "pytorch", "keras", "scikit-learn", "huggingface",
            "openai", "langchain", "vector database", "embedding", "fine-tuning",
            # AI Applications
            "chatbot", "recommendation system", "autonomous vehicle", "robotics",
            "speech recognition", "image recognition", "object detection",
            "sentiment analysis", "machine translation", "summarization",
            # AI Ethics & Concepts
            "ai ethics", "bias in ai", "explainable ai", "xai", "ai safety",
            "artificial general intelligence", "agi", "artificial superintelligence",
            "turing test", "ai alignment", "prompt engineering", "rag",
            "retrieval augmented generation", "agent", "multi-agent",
        ),
        description="""
        Artificial Intelligence encompasses the theory and development of computer systems 
        able to perform tasks that normally require human intelligence. This includes:
        - Machine Learning and Deep Learning
        - Natural Language Processing and Computer Vision
        - Neural Networks and their architectures
        - AI algorithms, models, and frameworks
        - AI applications and use cases
        - AI ethics, safety, and alignment
        - Prompt engineering and LLM techniques
        - Robotics and autonomous systems
        """
    ),
    "finance": DomainConfig(
        name="Finance",
        keywords=(
            "stock", "bond", "investment", "trading", "portfolio", "asset",
            "equity", "derivative", "option", "future", "forex", "crypto",
            "bitcoin", "ethereum", "blockchain", "defi", "banking",
            "loan", "mortgage", "credit", "interest rate", "inflation",
            "gdp", "economy", "financial market", "stock market", "dividend",
            "valuation", "financial analysis", "risk management", "hedge fund",
            "mutual fund", "etf", "index fund", "401k", "ira", "retirement",
            "tax", "accounting", "audit", "financial statement", "balance sheet",
            "income statement", "cash flow", "ratio analysis", "dcf", "capm",
        ),
        description="""
        Finance covers the management, creation, and study of money, investments, 
        and financial instruments. This includes personal finance, corporate finance,
        investments, banking, financial markets, and related economic concepts.
        """
    ),
    "medical": DomainConfig(
        name="Medicine",
        keywords=(
            "medicine", "medical", "health", "healthcare", "disease", "symptom",
            "diagnosis", "treatment", "therapy", "medication", "drug", "pharmacy",
            "surgery", "physician", "doctor", "nurse", "hospital", "clinic",
            "anatomy", "physiology", "pathology", "biology", "biochemistry",
            "genetics", "dna", "rna", "protein", "cell", "organ", "system",
            "cardiology", "neurology", "oncology", "pediatrics", "dermatology",
            "psychiatry", "psychology", "mental health", "epidemiology",
            "public health", "nutrition", "diet", "exercise", "vaccine",
            "immunology", "infection", "virus", "bacteria", "antibiotic",
        ),
        description="""
        Medicine encompasses the science and practice of diagnosing, treating, and 
        preventing disease. This includes medical specialties, healthcare systems,
        pharmaceuticals, anatomy, physiology, and public health.
        """
    ),
    "law": DomainConfig(
        name="Law",
        keywords=(
            "law", "legal", "court", "judge", "lawyer", "attorney", "solicitor",
            "barrister", "litigation", "lawsuit", "case", "precedent", "statute",
            "regulation", "contract", "agreement", "tort", "crime", "criminal",
            "civil", "property", "intellectual property", "patent", "trademark",
            "copyright", "constitutional", "administrative", "corporate", "business",
            "employment", "labor", "family", "immigration", "environmental",
            "tax law", "international law", "human rights", "jurisdiction",
            "evidence", "witness", "trial", "appeal", "verdict", "sentence",
        ),
        description="""
        Law covers the system of rules created and enforced through social or 
        governmental institutions to regulate behavior. This includes various legal
        fields, court procedures, contracts, and legal rights and obligations.
        """
    ),
}


def load_config(
    domain_key: str = "artificial_intelligence",
    custom_domain: Optional[DomainConfig] = None,
    llm_provider: str = "groq"  # "gemini" or "groq"
) -> ChatbotConfig:
    """
    Load the complete chatbot configuration.
    
    Args:
        domain_key: Key for predefined domain (e.g., "artificial_intelligence")
        custom_domain: Optional custom domain configuration to override
        llm_provider: Which LLM to use ("gemini" or "groq")
        
    Returns:
        ChatbotConfig instance with all settings
        
    Raises:
        ValueError: If domain_key is not found in predefined domains
    """
    gemini_config = None
    groq_config = None
    
    if llm_provider == "gemini":
        # Load Gemini configuration from environment
        gemini_config = GeminiConfig(
            api_key=os.getenv("GEMINI_API_KEY", ""),
            model_name=os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
            temperature=float(os.getenv("GEMINI_TEMPERATURE", "0.7")),
            max_output_tokens=int(os.getenv("GEMINI_MAX_TOKENS", "2048")),
        )
    elif llm_provider == "groq":
        # Load Groq configuration from environment
        groq_config = GroqConfig(
            api_key=os.getenv("GROQ_API_KEY", ""),
            model_name=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
            temperature=float(os.getenv("GROQ_TEMPERATURE", "0.7")),
            max_output_tokens=int(os.getenv("GROQ_MAX_TOKENS", "2048")),
        )
    else:
        raise ValueError(f"Unknown LLM provider: {llm_provider}. Use 'gemini' or 'groq'.")
    
    # Get domain configuration
    if custom_domain:
        domain_config = custom_domain
    else:
        if domain_key not in DOMAINS:
            available = ", ".join(DOMAINS.keys())
            raise ValueError(
                f"Unknown domain '{domain_key}'. "
                f"Available domains: {available}"
            )
        domain_config = DOMAINS[domain_key]
    
    # Load additional settings
    max_history = int(os.getenv("MAX_CONVERSATION_HISTORY", "5"))
    log_level = os.getenv("LOG_LEVEL", "INFO")
    
    return ChatbotConfig(
        gemini=gemini_config,
        groq=groq_config,
        domain=domain_config,
        max_conversation_history=max_history,
        log_level=log_level,
        llm_provider=llm_provider
    )


# Default configuration instance - lazy loaded
_config_instance = None


def get_config(llm_provider: str = "groq") -> ChatbotConfig:
    """
    Get the default configuration instance (lazy loaded).
    
    Args:
        llm_provider: Which LLM to use ("gemini" or "groq")
        
    Returns:
        ChatbotConfig instance
    """
    global _config_instance
    if _config_instance is None:
        _config_instance = load_config(llm_provider=llm_provider)
    return _config_instance