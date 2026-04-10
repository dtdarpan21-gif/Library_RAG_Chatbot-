"""Google Vertex AI LLM client."""

from typing import Dict, List, Optional, Any
from langchain_google_vertexai import ChatVertexAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from google.cloud import aiplatform
from ..utils.config import settings
from ..utils.logger import logger

class VertexAIClient:
    """Client for Google Vertex AI LLM services."""
    
    def __init__(self):
        """Initialize Vertex AI client."""
        self._initialize_vertexai()
        self._setup_llm()
    
    def _initialize_vertexai(self):
        """Initialize Vertex AI platform."""
        try:
            aiplatform.init(
                project=settings.project_id,
                location=settings.location
            )
            logger.info(f"Initialized Vertex AI for project: {settings.project_id}")
        except Exception as e:
            logger.error(f"Failed to initialize Vertex AI: {e}")
            raise
    
    def _setup_llm(self):
        """Setup the language model."""
        try:
            self.llm = ChatVertexAI(
                model_name=settings.model_name,
                project=settings.project_id,
                location=settings.location,
                temperature=0.1,  # Lower temperature for more consistent responses
                max_output_tokens=2048,
                top_p=0.8,
                top_k=40
            )
            logger.info(f"Initialized LLM: {settings.model_name}")
        except Exception as e:
            logger.error(f"Failed to setup LLM: {e}")
            raise
    
    def generate_response(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None
    ) -> str:
        """Generate response from the model."""
        try:
            # Convert message format
            langchain_messages = []
            
            if system_prompt:
                langchain_messages.append(SystemMessage(content=system_prompt))
            
            for message in messages:
                role = message.get("role", "user")
                content = message.get("content", "")
                
                if role == "user":
                    langchain_messages.append(HumanMessage(content=content))
                elif role == "assistant":
                    langchain_messages.append(AIMessage(content=content))
            
            # Generate response
            response = self.llm.invoke(langchain_messages)
            return response.content
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return "I apologize, but I encountered an error while processing your request."
    
    def generate_with_context(
        self,
        query: str,
        context: str,
        chat_history: List[Dict[str, str]] = None
    ) -> str:
        """Generate response with retrieved context."""
        
        system_prompt = """You are a helpful AI assistant that answers questions based on the provided context. 
        
Instructions:
1. Use ONLY the information provided in the context to answer questions
2. If the context doesn't contain enough information, clearly state that
3. Be concise but comprehensive in your responses
4. Cite relevant parts of the context when possible
5. If asked about something not in the context, politely decline and suggest what you can help with instead

Context:
{context}

Remember to be helpful, accurate, and honest about the limitations of your knowledge based on the provided context."""
        
        formatted_system_prompt = system_prompt.format(context=context)
        
        messages = chat_history or []
        messages.append({"role": "user", "content": query})
        
        return self.generate_response(messages, formatted_system_prompt)

# Global instance
vertex_ai_client = None

def get_llm_client() -> VertexAIClient:
    """Get or create VertexAI client instance."""
    global vertex_ai_client
    if vertex_ai_client is None:
        vertex_ai_client = VertexAIClient()
    return vertex_ai_client
