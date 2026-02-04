"""
Streamlit UI for Domain-Specific Chatbot

A modern, ChatGPT-like interface for your AI chatbot.
"""

import streamlit as st
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from config.settings import load_config, DOMAINS
from core.chatbot import Chatbot


# Page configuration
st.set_page_config(
    page_title="AI Domain Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .domain-badge {
        display: inline-block;
        padding: 0.3rem 0.8rem;
        background-color: #1f77b4;
        color: white;
        border-radius: 20px;
        font-size: 0.9rem;
        margin-bottom: 1rem;
    }
    .confidence-high { color: #28a745; }
    .confidence-medium { color: #ffc107; }
    .confidence-low { color: #dc3545; }
    .chat-container {
        max-width: 800px;
        margin: 0 auto;
    }
    .stChatMessage {
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)


def initialize_session():
    """Initialize session state variables."""
    if "chatbot" not in st.session_state:
        st.session_state.chatbot = None
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "current_domain" not in st.session_state:
        st.session_state.current_domain = "artificial_intelligence"
    if "selected_domain" not in st.session_state:
        st.session_state.selected_domain = "artificial_intelligence"


def init_chatbot(domain: str):
    """Initialize chatbot for given domain."""
    with st.spinner(f"🚀 Initializing {DOMAINS[domain].name} chatbot..."):
        config = load_config(domain)
        st.session_state.chatbot = Chatbot(config)
        st.session_state.current_domain = domain
        st.session_state.messages = []  # Clear messages on domain switch
        st.success(f"✅ Loaded {DOMAINS[domain].name} domain!")


def display_sidebar():
    """Display sidebar with controls."""
    with st.sidebar:
        st.title("⚙️ Settings")
        
        # Domain selection
        st.subheader("📚 Select Domain")
        domain_options = {
            "artificial_intelligence": "🤖 Artificial Intelligence",
            "finance": "💰 Finance",
            "medical": "🏥 Medical",
            "law": "⚖️ Law"
        }
        
        # Use a callback to handle domain change immediately
        def on_domain_change():
            new_domain = st.session_state.domain_selector
            if new_domain != st.session_state.current_domain:
                init_chatbot(new_domain)
        
        selected_domain = st.selectbox(
            "Choose a domain:",
            options=list(domain_options.keys()),
            format_func=lambda x: domain_options[x],
            index=list(domain_options.keys()).index(st.session_state.current_domain),
            key="domain_selector",
            on_change=on_domain_change
        )
        
        # Domain description
        domain_config = DOMAINS[selected_domain]
        st.info(f"**{domain_config.name}**\n\n{domain_config.description[:200]}...")
        
        st.divider()
        
        # Chat controls
        st.subheader("💬 Chat Controls")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🗑️ Clear Chat", use_container_width=True):
                st.session_state.messages = []
                if st.session_state.chatbot:
                    st.session_state.chatbot.clear_history()
                st.rerun()
        
        with col2:
            if st.button("📊 Status", use_container_width=True):
                if st.session_state.chatbot:
                    st.success(f"✅ API Connected\n🤖 Model: {st.session_state.chatbot.config.groq.model_name}\n📚 Domain: {st.session_state.chatbot.config.domain.name}")
                else:
                    st.error("❌ Not initialized")
        
        st.divider()
        
        # About
        st.subheader("ℹ️ About")
        st.markdown("""
        **Domain-Specific AI Chatbot**
        
        Powered by Groq (Llama 3.3 70B)
        
        Features:
        - Domain validation
        - Conversation memory
        - Out-of-domain detection
        """)


def display_chat_interface():
    """Display main chat interface."""
    # Header
    st.markdown('<div class="main-header">🤖 Domain-Specific AI Chatbot</div>', unsafe_allow_html=True)
    
    current_domain = DOMAINS[st.session_state.current_domain]
    st.markdown(f'<div class="sub-header">Currently chatting about: <span class="domain-badge">{current_domain.name}</span></div>', unsafe_allow_html=True)
    
    # Initialize chatbot if not exists
    if st.session_state.chatbot is None:
        init_chatbot(st.session_state.current_domain)
    
    chatbot = st.session_state.chatbot
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            # Show metadata for assistant messages
            if message["role"] == "assistant" and "metadata" in message:
                meta = message["metadata"]
                confidence = meta.get("confidence", 0)
                
                # Color code confidence
                if confidence >= 0.8:
                    conf_icon = "🟢"
                elif confidence >= 0.5:
                    conf_icon = "🟡"
                else:
                    conf_icon = "🔴"
                
                st.caption(f"{conf_icon} Confidence: {confidence:.2%} | Method: {meta.get('method', 'unknown')}")
    
    # Chat input
    if prompt := st.chat_input("Ask me anything about " + current_domain.name + "..."):
        # Add user message
        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })
        
        # Display user message immediately
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate response
        with st.chat_message("assistant"):
            with st.spinner("🤔 Thinking..."):
                try:
                    result = chatbot.process_query(prompt)
                    response = result["response"]
                    
                    # Display response
                    st.markdown(response)
                    
                    # Show validation info
                    if not result["is_domain_valid"]:
                        st.warning(f"⚠️ This question seems outside the {current_domain.name} domain.")
                    
                    # Add to message history with metadata
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response,
                        "metadata": {
                            "confidence": result["confidence"],
                            "method": result["method"],
                            "is_valid": result["is_domain_valid"]
                        }
                    })
                    
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
                    st.info("Please check your API key and try again.")


def main():
    """Main Streamlit app."""
    initialize_session()
    display_sidebar()
    display_chat_interface()


if __name__ == "__main__":
    main()