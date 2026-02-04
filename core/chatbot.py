"""
Main Chatbot class - The orchestrator of the domain-specific AI assistant.

This module implements the core Chatbot class that coordinates:
- Domain validation (DomainGuard)
- Prompt management (PromptEngine)
- LLM interaction (GroqClient)  # Changed from GeminiClient
- Conversation memory
- User interaction flow
"""

from typing import List, Optional, Dict, Any

from config.settings import ChatbotConfig, load_config
from core.domain_guard import DomainGuard, DomainCheckResult
from core.prompt_engine import PromptEngine
from llm.groq_client import GroqClient  # Changed from gemini_client import GeminiClient
from utils.helpers import ConversationMemory, clean_text, wrap_text
from utils.logger import get_logger


logger = get_logger(__name__)


class Chatbot:
    """
    Domain-Specific AI Chatbot.
    
    The main orchestrator class that coordinates all components:
    - Validates user queries against the domain
    - Manages conversation context and memory
    - Generates responses using the LLM
    - Handles user interactions
    
    Attributes:
        config: Chatbot configuration
        domain_guard: Domain validation component
        prompt_engine: Prompt construction component
        llm_client: Groq API client  # Changed from Gemini
        memory: Conversation memory manager
    """
    
    def __init__(
        self,
        config: Optional[ChatbotConfig] = None,
        domain_name: Optional[str] = None
    ):
        """
        Initialize the Chatbot.
        
        Args:
            config: Optional chatbot configuration (loads default if not provided)
            domain_name: Optional domain name to switch to
        """
        # Load configuration
        if config:
            self.config = config
        elif domain_name:
            self.config = load_config(domain_name)
        else:
            self.config = load_config()
        
        # Initialize components
        self.domain_guard = DomainGuard(self.config.domain)
        self.prompt_engine = PromptEngine(self.config.domain)
        self.llm_client = GroqClient(self.config.groq)  # Changed from GeminiClient(self.config.gemini)
        self.memory = ConversationMemory(self.config.max_conversation_history)
        
        # Conversation state
        self.conversation_active = False
        
        logger.info(
            f"Chatbot initialized for domain: {self.config.domain.name}"
        )
    
    def _validate_query(self, query: str) -> DomainCheckResult:
        """
        Validate if query belongs to the domain.
        
        Args:
            query: User's input query
            
        Returns:
            DomainCheckResult with validation details
        """
        return self.domain_guard.validate(query, self.llm_client)
    
    def _generate_response(self, query: str) -> str:
        """
        Generate response for a validated domain query.
        
        Args:
            query: Validated user query
            
        Returns:
            Generated response text
        """
        # Build chat prompt with conversation history
        messages = self.prompt_engine.build_chat_prompt(
            query,
            self.memory.get_history()
        )
        
        # Generate response
        response = self.llm_client.chat(messages)
        
        return response
    
    def process_query(self, query: str) -> Dict[str, Any]:
        """
        Process a user query through the complete pipeline.
        
        Pipeline:
        1. Clean and validate input
        2. Check domain relevance
        3. Generate response (if valid)
        4. Update conversation memory
        
        Args:
            query: User's input query
            
        Returns:
            Dictionary with response and metadata
        """
        # Clean the query
        clean_query = clean_text(query)
        
        if not clean_query:
            return {
                "response": "Please enter a valid question.",
                "is_domain_valid": False,
                "confidence": 0.0,
                "method": "none"
            }
        
        logger.info(f"Processing query: {clean_query[:50]}...")
        
        # Step 1: Domain validation
        validation = self._validate_query(clean_query)
        
        if not validation.is_valid:
            logger.info(f"Query rejected: {validation.reason}")
            
            # Add to memory (user asked, bot rejected)
            self.memory.add_turn("user", clean_query)
            self.memory.add_turn("assistant", "[OUT OF DOMAIN]")
            
            return {
                "response": self.domain_guard.get_rejection_message(),
                "is_domain_valid": False,
                "confidence": validation.confidence,
                "method": validation.method,
                "reason": validation.reason
            }
        
        # Step 2: Generate response
        logger.info(f"Query accepted ({validation.method}, conf={validation.confidence:.2f})")
        
        try:
            response = self._generate_response(clean_query)
            
            # Update memory
            self.memory.add_turn("user", clean_query)
            self.memory.add_turn("assistant", response)
            
            return {
                "response": response,
                "is_domain_valid": True,
                "confidence": validation.confidence,
                "method": validation.method,
                "reason": validation.reason
            }
            
        except Exception as e:
            logger.error(f"Response generation failed: {e}")
            return {
                "response": (
                    "I apologize, but I encountered an error while generating "
                    f"a response. Please try again. Error: {str(e)}"
                ),
                "is_domain_valid": True,
                "confidence": 0.0,
                "method": "error",
                "reason": str(e)
            }
    
    def chat(self, query: str) -> str:
        """
        Simple chat interface - process query and return response.
        
        Args:
            query: User's input query
            
        Returns:
            Response string
        """
        result = self.process_query(query)
        return result["response"]
    
    def start_interactive_session(self) -> None:
        """
        Start an interactive CLI chat session.
        
        Runs a loop that:
        - Displays welcome message
        - Accepts user input
        - Processes queries
        - Handles special commands
        """
        self.conversation_active = True
        
        # Print welcome message
        print("\n" + "=" * 60)
        print(self.prompt_engine.get_welcome_message())
        print("=" * 60 + "\n")
        
        while self.conversation_active:
            try:
                # Get user input
                user_input = input("You: ").strip()
                
                if not user_input:
                    continue
                
                # Handle special commands
                if self._handle_command(user_input):
                    continue
                
                # Process query
                result = self.process_query(user_input)
                
                # Display response
                response = result["response"]
                print(f"\n🤖 Assistant:\n{wrap_text(response)}\n")
                
                # Log validation info in debug mode
                if not result["is_domain_valid"]:
                    print(f"   [Domain check: {result['method']}, confidence: {result['confidence']:.2f}]")
                
            except KeyboardInterrupt:
                print("\n\nGoodbye! 👋")
                break
            except EOFError:
                print("\n\nGoodbye! 👋")
                break
            except Exception as e:
                logger.error(f"Session error: {e}")
                print(f"\n❌ Error: {e}\n")
    
    def _handle_command(self, command: str) -> bool:
        """
        Handle special chat commands.
        
        Args:
            command: User input that might be a command
            
        Returns:
            True if command was handled
        """
        cmd = command.lower()
        
        if cmd in ["quit", "exit", "bye", "goodbye"]:
            print("\n👋 Thank you for using the assistant. Goodbye!")
            self.conversation_active = False
            return True
        
        if cmd == "help":
            print(f"\n{self.prompt_engine.get_domain_help_message()}\n")
            return True
        
        if cmd == "clear":
            self.memory.clear()
            print("\n🗑️  Conversation history cleared.\n")
            return True
        
        if cmd == "domain":
            print(f"\n📚 Current Domain: {self.config.domain.name}")
            print(f"   Description: {self.config.domain.description[:100]}...")
            print(f"   Keywords: {len(self.config.domain.keywords)} terms loaded\n")
            return True
        
        if cmd == "history":
            if self.memory.is_empty():
                print("\n📭 No conversation history yet.\n")
            else:
                print(f"\n💬 Conversation History ({len(self.memory)} turns):")
                for i, turn in enumerate(self.memory.history, 1):
                    role = turn['role'].capitalize()
                    content = turn['content'][:80]
                    if len(turn['content']) > 80:
                        content += "..."
                    print(f"   {i}. {role}: {content}")
                print()
            return True
        
        if cmd == "status":
            print(f"\n📊 Chatbot Status:")
            print(f"   Domain: {self.config.domain.name}")
            print(f"   Model: {self.config.groq.model_name}")  # Changed from self.config.gemini.model_name
            print(f"   Memory: {len(self.memory)} / {self.config.max_conversation_history * 2} turns")
            print(f"   API Available: {'✅' if self.llm_client.is_available() else '❌'}\n")
            return True
        
        return False
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        """
        Get current conversation history.
        
        Returns:
            List of conversation turns
        """
        return self.memory.get_history()
    
    def clear_history(self) -> None:
        """Clear conversation history."""
        self.memory.clear()
        logger.info("Conversation history cleared")
    
    def switch_domain(self, domain_key: str) -> bool:
        """
        Switch to a different predefined domain.
        
        Args:
            domain_key: Key for the new domain
            
        Returns:
            True if switch was successful
        """
        try:
            from config.settings import load_config, DOMAINS
            
            if domain_key not in DOMAINS:
                logger.error(f"Unknown domain: {domain_key}")
                return False
            
            # Load new configuration
            self.config = load_config(domain_key)
            
            # Reinitialize components
            self.domain_guard = DomainGuard(self.config.domain)
            self.prompt_engine = PromptEngine(self.config.domain)
            self.memory.clear()
            
            logger.info(f"Switched to domain: {self.config.domain.name}")
            return True
            
        except Exception as e:
            logger.error(f"Domain switch failed: {e}")
            return False
    
    @property
    def current_domain(self) -> str:
        """Get current domain name."""
        return self.config.domain.name
    
    @property
    def is_ready(self) -> bool:
        """Check if chatbot is ready to accept queries."""
        return self.llm_client.is_available()