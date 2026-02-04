"""
Helper utilities for the Domain-Specific Chatbot.

Common helper functions used across the application.
"""

import re
from typing import List, Optional


def clean_text(text: str) -> str:
    """
    Clean and normalize text input.
    
    Args:
        text: Raw input text
        
    Returns:
        Cleaned text with normalized whitespace
    """
    # Remove extra whitespace
    text = ' '.join(text.split())
    # Remove special characters that might cause issues
    text = re.sub(r'[^\w\s\-.,!?():;"\'/@#$%&*+=<>[\]{}|^~`]', '', text)
    return text.strip()


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate text to maximum length.
    
    Args:
        text: Input text
        max_length: Maximum allowed length
        suffix: Suffix to add if truncated
        
    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def format_list(items: List[str], bullet: str = "•") -> str:
    """
    Format a list of items with bullet points.
    
    Args:
        items: List of items to format
        bullet: Bullet character to use
        
    Returns:
        Formatted string
    """
    return '\n'.join(f"{bullet} {item}" for item in items)


def extract_keywords(text: str) -> List[str]:
    """
    Extract potential keywords from text.
    
    Args:
        text: Input text
        
    Returns:
        List of keywords (lowercase words > 2 characters)
    """
    # Remove punctuation and split
    words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
    return list(set(words))  # Remove duplicates


def calculate_similarity_score(text1: str, text2: str) -> float:
    """
    Calculate a simple similarity score between two texts.
    
    Uses word overlap as a basic similarity measure.
    
    Args:
        text1: First text
        text2: Second text
        
    Returns:
        Similarity score between 0.0 and 1.0
    """
    words1 = set(extract_keywords(text1))
    words2 = set(extract_keywords(text2))
    
    if not words1 or not words2:
        return 0.0
    
    intersection = words1 & words2
    union = words1 | words2
    
    return len(intersection) / len(union)


def format_conversation_history(
    history: List[dict],
    max_turns: Optional[int] = None
) -> str:
    """
    Format conversation history for display or prompt inclusion.
    
    Args:
        history: List of conversation turns with 'role' and 'content' keys
        max_turns: Maximum number of turns to include (most recent)
        
    Returns:
        Formatted conversation string
    """
    if max_turns:
        history = history[-max_turns:]
    
    formatted = []
    for turn in history:
        role = turn.get('role', 'unknown').capitalize()
        content = turn.get('content', '')
        formatted.append(f"{role}: {content}")
    
    return '\n'.join(formatted)


def is_question(text: str) -> bool:
    """
    Check if text appears to be a question.
    
    Args:
        text: Input text
        
    Returns:
        True if text looks like a question
    """
    text = text.strip().lower()
    
    # Check for question mark
    if text.endswith('?'):
        return True
    
    # Check for question words
    question_starters = (
        'what', 'how', 'why', 'when', 'where', 'who', 'which',
        'can', 'could', 'would', 'should', 'will', 'is', 'are',
        'was', 'were', 'do', 'does', 'did', 'have', 'has',
        'explain', 'describe', 'tell', 'show', 'help'
    )
    
    return text.startswith(question_starters)


def wrap_text(text: str, width: int = 80) -> str:
    """
    Wrap text to specified width.
    
    Args:
        text: Input text
        width: Maximum line width
        
    Returns:
        Wrapped text
    """
    lines = []
    current_line = []
    current_length = 0
    
    for word in text.split():
        word_length = len(word)
        
        if current_length + word_length + len(current_line) > width:
            lines.append(' '.join(current_line))
            current_line = [word]
            current_length = word_length
        else:
            current_line.append(word)
            current_length += word_length
    
    if current_line:
        lines.append(' '.join(current_line))
    
    return '\n'.join(lines)


class ConversationMemory:
    """
    Simple conversation memory manager.
    
    Stores recent conversation turns with a maximum capacity.
    """
    
    def __init__(self, max_turns: int = 5):
        """
        Initialize conversation memory.
        
        Args:
            max_turns: Maximum number of conversation turns to store
        """
        self.max_turns = max_turns
        self.history: List[dict] = []
    
    def add_turn(self, role: str, content: str) -> None:
        """
        Add a conversation turn.
        
        Args:
            role: Speaker role ('user' or 'assistant')
            content: Message content
        """
        self.history.append({
            'role': role,
            'content': content,
            'timestamp': __import__('time').time()
        })
        
        # Keep only recent turns
        if len(self.history) > self.max_turns * 2:  # *2 for user + assistant pairs
            self.history = self.history[-self.max_turns * 2:]
    
    def get_history(self, max_turns: Optional[int] = None) -> List[dict]:
        """
        Get conversation history.
        
        Args:
            max_turns: Maximum turns to return (defaults to self.max_turns)
            
        Returns:
            List of conversation turns
        """
        max_turns = max_turns or self.max_turns
        return self.history[-max_turns * 2:]
    
    def clear(self) -> None:
        """Clear all conversation history."""
        self.history.clear()
    
    def is_empty(self) -> bool:
        """Check if memory is empty."""
        return len(self.history) == 0
    
    def __len__(self) -> int:
        """Return number of turns in memory."""
        return len(self.history)
