"""
Domain-Specific AI Chatbot - Entry Point

This is the main entry point for the domain-specific chatbot application.
It initializes the chatbot and starts the interactive session.

Usage:
    python app.py                    # Start with default domain (AI)
    python app.py --domain finance   # Start with Finance domain
    python app.py --domain medical   # Start with Medical domain
    python app.py --domain law       # Start with Law domain
    python app.py --single "Your question here"  # Single query mode
"""

import argparse
import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from config.settings import load_config, DOMAINS
from core.chatbot import Chatbot
from utils.logger import get_logger, setup_logger


logger = get_logger(__name__)


def parse_arguments() -> argparse.Namespace:
    """
    Parse command-line arguments.
    
    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        description="Domain-Specific AI Chatbot powered by Groq",  # Changed from Gemini
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
Available Domains:
{chr(10).join(f"  • {key}: {config.name}" for key, config in DOMAINS.items())}

Examples:
  python app.py                           # Interactive mode (AI domain)
  python app.py --domain finance          # Interactive mode (Finance)
  python app.py --single "What is ML?"    # Single query mode
  python app.py --list-domains            # List all available domains
        """
    )
    
    parser.add_argument(
        "--domain", "-d",
        type=str,
        default="artificial_intelligence",
        help="Domain to use (default: artificial_intelligence)"
    )
    
    parser.add_argument(
        "--single", "-s",
        type=str,
        metavar="QUERY",
        help="Single query mode - ask one question and exit"
    )
    
    parser.add_argument(
        "--list-domains", "-l",
        action="store_true",
        help="List all available domains and exit"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose logging"
    )
    
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check API connectivity and exit"
    )
    
    return parser.parse_args()


def list_domains() -> None:
    """Display all available domains."""
    print("\n📚 Available Domains:\n")
    
    for key, config in DOMAINS.items():
        print(f"  {key}")
        print(f"    Name: {config.name}")
        print(f"    Keywords: {len(config.keywords)} terms")
        desc = config.description.strip()[:100]
        print(f"    Description: {desc}...")
        print()
    
    print(f"Use --domain <key> to select a domain\n")


def check_api() -> bool:
    """
    Check if Groq API is accessible.  # Changed from Gemini
    
    Returns:
        True if API is working
    """
    print("\n🔍 Checking Groq API connectivity...\n")  # Changed from Gemini
    
    try:
        config = load_config()
        chatbot = Chatbot(config)
        
        if chatbot.is_ready:
            print("✅ Groq API is accessible!")  # Changed from Gemini
            print(f"   Model: {config.groq.model_name}")  # Changed from config.gemini
            print(f"   Domain: {config.domain.name}\n")
            return True
        else:
            print("❌ Groq API is not accessible.")  # Changed from Gemini
            print("   Please check your API key in .env file\n")
            return False
            
    except ValueError as e:
        print(f"❌ Configuration error: {e}\n")
        return False
    except Exception as e:
        print(f"❌ Error: {e}\n")
        return False


def run_single_query(chatbot: Chatbot, query: str) -> None:
    """
    Run a single query and display result.
    
    Args:
        chatbot: Initialized chatbot instance
        query: User query string
    """
    print(f"\n📝 Query: {query}\n")
    
    result = chatbot.process_query(query)
    
    print(f"🤖 Response:\n{result['response']}\n")
    
    # Show validation info
    print(f"📊 Validation:")
    print(f"   Valid: {'✅' if result['is_domain_valid'] else '❌'}")
    print(f"   Method: {result['method']}")
    print(f"   Confidence: {result['confidence']:.2f}")
    if result.get('reason'):
        print(f"   Reason: {result['reason']}")
    print()


def main() -> int:
    """
    Main entry point.
    
    Returns:
        Exit code (0 for success, 1 for error)
    """
    args = parse_arguments()
    
    # Setup logging
    log_level = "DEBUG" if args.verbose else "INFO"
    setup_logger(level=log_level)
    
    # Handle special commands
    if args.list_domains:
        list_domains()
        return 0
    
    if args.check:
        return 0 if check_api() else 1
    
    # Validate domain
    if args.domain not in DOMAINS:
        print(f"\n❌ Unknown domain: '{args.domain}'")
        print(f"   Available domains: {', '.join(DOMAINS.keys())}")
        print(f"   Use --list-domains to see all options\n")
        return 1
    
    try:
        # Load configuration
        print(f"\n🚀 Initializing chatbot...")
        config = load_config(args.domain)
        print(f"   Domain: {config.domain.name}")
        print(f"   Model: {config.groq.model_name}")  # Changed from config.gemini
        
        # Initialize chatbot
        chatbot = Chatbot(config)
        
        if not chatbot.is_ready:
            print("\n❌ Failed to initialize chatbot. Check your API key.")
            return 1
        
        print("   ✅ Ready!\n")
        
        # Run in appropriate mode
        if args.single:
            run_single_query(chatbot, args.single)
        else:
            chatbot.start_interactive_session()
        
        return 0
        
    except ValueError as e:
        print(f"\n❌ Configuration Error: {e}\n")
        return 1
    except Exception as e:
        logger.exception("Unexpected error")
        print(f"\n❌ Error: {e}\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())