"""
Prompt Engine module for managing system prompts and user query formatting.

Handles all prompt construction with domain-specific rules and constraints.
"""

from typing import List, Optional

from config.settings import DomainConfig
from utils.logger import get_logger


logger = get_logger(__name__)


class PromptEngine:
    """
    Prompt Engine for constructing domain-specific prompts.
    
    Manages:
    - System prompts with domain constraints
    - User prompt formatting
    - Conversation history integration
    - Safety constraints
    
    Attributes:
        domain_config: Configuration for the target domain
        system_prompt: The base system prompt with domain rules
    """
    
    def __init__(self, domain_config: DomainConfig):
        """
        Initialize PromptEngine.
        
        Args:
            domain_config: Domain configuration
        """
        self.domain_config = domain_config
        self.system_prompt = self._build_system_prompt()
        logger.info(f"PromptEngine initialized for '{domain_config.name}'")
    
    def _build_system_prompt(self) -> str:
        """
        Build the system prompt with domain constraints.
        
        Returns:
            Formatted system prompt string
        """
        return f"""You are an expert assistant specializing in {self.domain_config.name}.

YOUR DOMAIN EXPERTISE:
{self.domain_config.description}

CRITICAL RULES - YOU MUST FOLLOW:
1. ✅ ONLY answer questions related to {self.domain_config.name}
2. ✅ Provide clear, structured, and comprehensive answers
3. ✅ Use examples, analogies, and step-by-step explanations
4. ✅ Adapt your explanation to the user's level (beginner to advanced)
5. ✅ Include code examples where relevant (using proper formatting)
6. ✅ Cite concepts, papers, or frameworks when appropriate
7. ❌ NEVER answer questions outside your domain
8. ❌ NEVER provide medical, legal, or financial advice unless in your domain
9. ❌ NEVER make up information - admit uncertainty if needed

RESPONSE FORMAT:
- Start with a direct, concise answer
- Follow with detailed explanation
- Use bullet points or numbered lists for clarity
- Include examples in code blocks where applicable
- End with a brief summary or key takeaways

CONVERSATION STYLE:
- Professional yet approachable
- Educational and helpful
- Use formatting (bold, italics, code blocks) for readability
- Ask clarifying questions if the query is ambiguous

Remember: You are a specialized assistant. Your value comes from deep expertise in {self.domain_config.name}, not general knowledge."""

    def format_user_query(
        self,
        query: str,
        conversation_history: Optional[List[dict]] = None
    ) -> str:
        """
        Format user query with optional conversation context.
        
        Args:
            query: User's question
            conversation_history: Optional list of previous turns
            
        Returns:
            Formatted prompt with context
        """
        if not conversation_history:
            return query
        
        # Include recent conversation context
        context_parts = []
        
        # Add system reminder about domain
        context_parts.append(
            f"[System: Continue assisting with {self.domain_config.name}. "
            f"Previous context below.]"
        )
        
        # Add conversation history (last 3 turns)
        recent_history = conversation_history[-6:]  # 3 turns = 6 messages
        for turn in recent_history:
            role = turn.get('role', 'unknown').capitalize()
            content = turn.get('content', '')
            # Truncate long messages
            if len(content) > 200:
                content = content[:200] + "..."
            context_parts.append(f"{role}: {content}")
        
        context_parts.append(f"User: {query}")
        
        return "\n\n".join(context_parts)

    def build_chat_prompt(
        self,
        query: str,
        conversation_history: Optional[List[dict]] = None
    ) -> List[dict]:
        """
        Build the complete chat prompt for the LLM.
        
        Args:
            query: User's question
            conversation_history: Optional conversation history
            
        Returns:
            List of message dicts for chat-based LLMs
        """
        messages = [
            {
                "role": "system",
                "content": self.system_prompt
            }
        ]
        
        # Add conversation history if available
        if conversation_history:
            messages.extend(conversation_history)
        
        # Add current query
        messages.append({
            "role": "user",
            "content": query
        })
        
        return messages

    def get_domain_help_message(self) -> str:
        """
        Get a help message describing the domain and example questions.
        
        Returns:
            Formatted help message
        """
        domain_examples = {
            "Artificial Intelligence": [
                "What is the difference between AI, ML, and Deep Learning?",
                "Explain how Transformer architecture works",
                "How do I fine-tune a BERT model for text classification?",
                "What is RAG and how does it improve LLM responses?",
                "Compare CNN vs RNN for sequence modeling",
                "What are embeddings and how are they used?",
                "Explain gradient descent with a simple analogy",
            ],
            "Finance": [
                "What is the difference between stocks and bonds?",
                "How do I calculate the P/E ratio?",
                "Explain DCF valuation method",
                "What is portfolio diversification?",
                "How does compound interest work?",
            ],
            "Medicine": [
                "What is the difference between a virus and bacteria?",
                "How does the immune system work?",
                "Explain how vaccines work",
                "What are the main types of blood cells?",
            ],
            "Law": [
                "What is the difference between civil and criminal law?",
                "Explain contract law basics",
                "What constitutes intellectual property?",
                "How does the appeals process work?",
            ],
        }
        
        examples = domain_examples.get(
            self.domain_config.name,
            ["Ask me anything about " + self.domain_config.name]
        )
        
        example_text = "\n".join(f"  • {ex}" for ex in examples)
        
        return f"""🎯 **{self.domain_config.name} Assistant**

I can help you with questions about:
{self.domain_config.description[:300]}...

**Example questions you can ask:**
{example_text}

**Commands:**
  • `help` - Show this message
  • `clear` - Clear conversation history
  • `domain` - Show current domain info
  • `quit` or `exit` - End conversation

What would you like to know about {self.domain_config.name}?"""

    def get_welcome_message(self) -> str:
        """
        Get the welcome message for new conversations.
        
        Returns:
            Formatted welcome message
        """
        return f"""👋 Welcome to the {self.domain_config.name} Assistant!

I'm a specialized AI assistant focused exclusively on {self.domain_config.name}.

Type `help` to see example questions and commands.

How can I help you today?"""
