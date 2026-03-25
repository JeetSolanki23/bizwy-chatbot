"""
OpenAI Service
Handles interactions with OpenAI API including function calling orchestration
"""
import json
from typing import Dict, Any, Optional
from openai import AsyncOpenAI
from config import settings
from app.models.chat import ConversationContext, MessageRole, ChatMessage
from app.services.function_definitions import get_function_definitions, get_system_prompt
from app.infrastructure.api.platform_client import PlatformAPIClient
from app.utils.logger import get_logger

logger = get_logger(__name__)


class OpenAIService:
    """Service for OpenAI API interactions with function calling"""
    
    def __init__(self, platform_client: PlatformAPIClient):
        """
        Initialize OpenAI service
        
        Args:
            platform_client: Platform API client for function execution
        """
        self.platform_client = platform_client
        self.client = AsyncOpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url
        )
        self.model = settings.openai_model
        self.functions = get_function_definitions()
        logger.info(f"OpenAI service initialized with model: {self.model}")
    
    async def chat(
        self,
        context: ConversationContext,
        user_message: str
    ) -> str:
        """
        Process a chat message and return AI response
        
        Args:
            context: Conversation context with history
            user_message: New message from user
            
        Returns:
            AI assistant's response
        """
        # Add user message to context
        context.add_message(MessageRole.USER, user_message)
        
        # Ensure system prompt is present
        if not any(msg.role == MessageRole.SYSTEM for msg in context.messages):
            context.messages.insert(
                0,
                ChatMessage(role=MessageRole.SYSTEM, content=get_system_prompt())
            )
        
        # Manage context window size
        context.clear_old_messages(keep_last=20)
        
        # Get messages in OpenAI format
        messages = context.get_messages_for_api()
        
        try:
            # Initial API call
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                functions=self.functions,
                function_call="auto",
                temperature=0.7,
                max_tokens=1000
            )
            
            assistant_message = response.choices[0].message
            
            # Handle function calling loop
            max_iterations = 5  # Prevent infinite loops
            iteration = 0
            
            while assistant_message.function_call and iteration < max_iterations:
                iteration += 1
                function_name = assistant_message.function_call.name
                function_args = json.loads(assistant_message.function_call.arguments)
                
                logger.info(f"Function call: {function_name} with args: {function_args}")
                
                # Execute the function
                function_result = await self._execute_function(function_name, function_args)
                
                # Add assistant's function call to context
                context.add_message(
                    MessageRole.ASSISTANT,
                    "",
                    function_call={
                        "name": function_name,
                        "arguments": json.dumps(function_args)
                    }
                )
                
                # Add function result to context
                context.add_message(
                    MessageRole.FUNCTION,
                    json.dumps(function_result),
                    name=function_name
                )
                
                # Get next response from AI
                messages = context.get_messages_for_api()
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    functions=self.functions,
                    function_call="auto",
                    temperature=0.7,
                    max_tokens=1000
                )
                
                assistant_message = response.choices[0].message
            
            # Get final response
            final_response = assistant_message.content or "I apologize, but I couldn't generate a response."
            
            # Add assistant's final message to context
            context.add_message(MessageRole.ASSISTANT, final_response)
            
            return final_response
            
        except Exception as e:
            logger.error(f"Error in OpenAI chat: {e}", exc_info=True)
            error_message = "I apologize, but I encountered an error processing your request. Please try again."
            context.add_message(MessageRole.ASSISTANT, error_message)
            return error_message
    
    async def _execute_function(self, function_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a function call by routing to appropriate platform API
        
        Args:
            function_name: Name of the function to execute
            arguments: Function arguments
            
        Returns:
            Function execution result
        """
        try:
            # Route to appropriate API method
            if function_name == "search_products":
                result = await self.platform_client.search_products(**arguments)
            
            elif function_name == "get_product_details":
                result = await self.platform_client.get_product_details(arguments["product_id"])
            
            elif function_name == "check_product_stock":
                result = await self.platform_client.get_product_stock(arguments["product_id"])
            
            elif function_name == "get_low_stock_products":
                result = await self.platform_client.get_low_stock_products(**arguments)
            
            elif function_name == "create_order":
                result = await self.platform_client.create_order(arguments)
            
            elif function_name == "get_order_status":
                result = await self.platform_client.get_order_status(arguments["order_id"])
            
            elif function_name == "cancel_order":
                result = await self.platform_client.cancel_order(**arguments)
            
            elif function_name == "get_sales_analytics":
                result = await self.platform_client.get_sales_analytics(**arguments)
            
            elif function_name == "get_product_recommendations":
                result = await self.platform_client.get_product_recommendations(**arguments)
            
            elif function_name == "get_inventory_analysis":
                result = await self.platform_client.get_inventory_analysis()
            
            elif function_name == "get_customer_orders":
                result = await self.platform_client.get_customer_orders(**arguments)
            
            else:
                result = {"error": f"Unknown function: {function_name}"}
                logger.warning(f"Unknown function called: {function_name}")
            
            logger.info(f"Function {function_name} executed successfully")
            return {"success": True, "data": result}
            
        except Exception as e:
            logger.error(f"Error executing function {function_name}: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to execute the requested operation"
            }
