"""
LLM service using Ollama and LangChain.

Handles chat interactions with context from papers and annotations.
"""
from typing import List, Dict, Any, Optional
import json

from langchain_community.llms import Ollama
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.schema import SystemMessage, HumanMessage, AIMessage
from langchain.memory import ConversationBufferMemory

from app.core.config import settings


class LLMService:
    """
    Service for LLM interactions using Ollama and LangChain.

    Provides context-aware chat capabilities with scientific papers,
    including annotations and previous messages.
    """

    def __init__(self):
        """Initialize LLM service with Ollama."""
        self.llm = Ollama(
            base_url=settings.OLLAMA_BASE_URL,
            model=settings.OLLAMA_MODEL,
            temperature=settings.OLLAMA_TEMPERATURE,
        )

        # System prompt for scientific paper assistant
        self.system_prompt = """You are an intelligent assistant helping users understand and analyze scientific papers.

Your capabilities:
- Answer questions about the paper's content, methodology, and findings
- Explain complex concepts in simpler terms
- Summarize sections or the entire paper
- Discuss implications and connections to other research
- Help with critical analysis and evaluation

Guidelines:
- Be accurate and cite specific parts of the paper when relevant
- If you're unsure about something, say so rather than guessing
- Use clear, academic language while remaining accessible
- When referencing annotations or highlights, acknowledge that the user found them important
- If asked about something not in the paper, clarify the scope of available information

The paper content and any user annotations will be provided as context below."""

    async def check_ollama_status(self) -> bool:
        """
        Check if Ollama is available and responding.

        Returns:
            bool: True if Ollama is available, False otherwise
        """
        try:
            # Try a simple request
            self.llm.invoke("test")
            return True
        except Exception as e:
            print(f"Ollama not available: {str(e)}")
            return False

    def _build_context(
        self,
        paper_content: str,
        annotations: Optional[List[Dict[str, Any]]] = None,
        max_length: int = None
    ) -> str:
        """
        Build context string from paper and annotations.

        Args:
            paper_content: The full paper text
            annotations: List of user annotations
            max_length: Maximum context length in characters

        Returns:
            str: Formatted context string
        """
        context_parts = []

        # Add paper content (truncated if necessary)
        if max_length:
            paper_excerpt = paper_content[:max_length // 2]
            context_parts.append(f"=== PAPER CONTENT (excerpt) ===\n{paper_excerpt}\n")
        else:
            context_parts.append(f"=== PAPER CONTENT ===\n{paper_content}\n")

        # Add annotations if available
        if annotations and settings.ANNOTATION_CONTEXT_ENABLED:
            context_parts.append("\n=== USER ANNOTATIONS ===")
            for i, ann in enumerate(annotations, 1):
                ann_type = ann.get("type", "note")
                text = ann.get("selected_text", "")
                note = ann.get("note_content", "")

                context_parts.append(f"\n[Annotation {i}] ({ann_type})")
                if text:
                    context_parts.append(f"Highlighted text: {text}")
                if note:
                    context_parts.append(f"User note: {note}")

        return "\n".join(context_parts)

    def _build_chat_history(self, messages: List[Dict[str, Any]]) -> List:
        """
        Convert message history to LangChain format.

        Args:
            messages: List of message dicts with 'role' and 'content'

        Returns:
            List of LangChain message objects
        """
        langchain_messages = []

        for msg in messages:
            role = msg.get("role")
            content = msg.get("content", "")

            if role == "user":
                langchain_messages.append(HumanMessage(content=content))
            elif role == "assistant":
                langchain_messages.append(AIMessage(content=content))
            elif role == "system":
                langchain_messages.append(SystemMessage(content=content))

        return langchain_messages

    async def generate_response(
        self,
        user_message: str,
        paper_content: str,
        annotations: Optional[List[Dict[str, Any]]] = None,
        chat_history: Optional[List[Dict[str, Any]]] = None,
    ) -> str:
        """
        Generate a response to the user's message.

        Args:
            user_message: The user's question/message
            paper_content: The paper's content
            annotations: User's annotations on the paper
            chat_history: Previous messages in the conversation

        Returns:
            str: The assistant's response
        """
        try:
            # Build context from paper and annotations
            context = self._build_context(
                paper_content,
                annotations,
                max_length=settings.MAX_CONTEXT_LENGTH
            )

            # Build the full prompt
            messages = [
                SystemMessage(content=self.system_prompt),
                SystemMessage(content=context),
            ]

            # Add chat history if available
            if chat_history:
                history_messages = self._build_chat_history(chat_history[-10:])  # Last 10 messages
                messages.extend(history_messages)

            # Add current user message
            messages.append(HumanMessage(content=user_message))

            # Convert to prompt string for Ollama
            prompt_text = "\n\n".join([
                f"{msg.type.upper()}: {msg.content}" for msg in messages
            ])

            # Generate response
            response = await self.llm.ainvoke(prompt_text)

            return response

        except Exception as e:
            raise Exception(f"Error generating response: {str(e)}")

    async def generate_title(self, first_message: str) -> str:
        """
        Generate a title for a chat session based on the first message.

        Args:
            first_message: The user's first message

        Returns:
            str: A short title (3-5 words)
        """
        try:
            prompt = f"""Generate a very short title (3-5 words) for a conversation that starts with this question:
"{first_message}"

Respond with ONLY the title, nothing else."""

            title = await self.llm.ainvoke(prompt)
            # Clean up the response
            title = title.strip().strip('"').strip("'")
            # Limit length
            words = title.split()
            if len(words) > 5:
                title = " ".join(words[:5])

            return title

        except Exception:
            # Fallback to generic title
            return "New Chat"


# Global instance
llm_service = LLMService()
