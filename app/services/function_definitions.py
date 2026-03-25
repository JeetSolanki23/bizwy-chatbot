"""
Function Definitions for OpenAI Function Calling
Defines all available functions that the AI can call
"""
from typing import List, Dict, Any


def get_function_definitions() -> List[Dict[str, Any]]:
    """
    Returns list of function definitions for OpenAI function calling
    
    These functions are presented to the AI model, which decides when and how to call them
    """
    return [
        {
            "name": "search_products",
            "description": "Search for products in the catalog with optional filters. Use this when the user asks about products, wants to browse items, or needs product information.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query text (product name, keywords, etc.)"
                    },
                    "category": {
                        "type": "string",
                        "description": "Filter by product category"
                    },
                    "min_price": {
                        "type": "number",
                        "description": "Minimum price filter"
                    },
                    "max_price": {
                        "type": "number",
                        "description": "Maximum price filter"
                    },
                    "in_stock": {
                        "type": "boolean",
                        "description": "Filter to show only in-stock products"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of results to return (default: 10)"
                    }
                },
                "required": []
            }
        },
        {
            "name": "get_product_details",
            "description": "Get detailed information about a specific product by its ID. Use when the user asks for details about a particular product.",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_id": {
                        "type": "string",
                        "description": "The unique identifier of the product"
                    }
                },
                "required": ["product_id"]
            }
        },
        {
            "name": "check_product_stock",
            "description": "Check the current stock level for a specific product. Use when the user asks about product availability or stock status.",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_id": {
                        "type": "string",
                        "description": "The unique identifier of the product"
                    }
                },
                "required": ["product_id"]
            }
        },
        {
            "name": "get_low_stock_products",
            "description": "Get a list of products with low stock levels. Useful for inventory management and restocking suggestions.",
            "parameters": {
                "type": "object",
                "properties": {
                    "threshold": {
                        "type": "integer",
                        "description": "Stock threshold to consider as 'low' (default: 10)"
                    },
                    "category": {
                        "type": "string",
                        "description": "Filter by product category"
                    }
                },
                "required": []
            }
        },
        {
            "name": "create_order",
            "description": "Create a new order for the customer. Use when the user wants to place an order or make a purchase.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "Customer identifier"
                    },
                    "items": {
                        "type": "array",
                        "description": "List of order items",
                        "items": {
                            "type": "object",
                            "properties": {
                                "product_id": {"type": "string"},
                                "quantity": {"type": "integer"},
                                "price": {"type": "number"}
                            },
                            "required": ["product_id", "quantity"]
                        }
                    },
                    "shipping_address": {
                        "type": "object",
                        "description": "Shipping address details"
                    },
                    "payment_method": {
                        "type": "string",
                        "description": "Payment method (e.g., 'credit_card', 'debit_card', 'net_banking')"
                    }
                },
                "required": ["customer_id", "items"]
            }
        },
        {
            "name": "get_order_status",
            "description": "Check the status of an existing order. Use when the user asks about their order status or tracking.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "The unique identifier of the order"
                    }
                },
                "required": ["order_id"]
            }
        },
        {
            "name": "cancel_order",
            "description": "Cancel an existing order. Use when the user wants to cancel their order.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "The unique identifier of the order to cancel"
                    },
                    "reason": {
                        "type": "string",
                        "description": "Reason for cancellation"
                    }
                },
                "required": ["order_id"]
            }
        },
        {
            "name": "get_sales_analytics",
            "description": "Get sales analytics data for business insights. Use when owner asks for sales reports, trends, or performance metrics.",
            "parameters": {
                "type": "object",
                "properties": {
                    "start_date": {
                        "type": "string",
                        "description": "Start date in ISO format (YYYY-MM-DD)"
                    },
                    "end_date": {
                        "type": "string",
                        "description": "End date in ISO format (YYYY-MM-DD)"
                    },
                    "group_by": {
                        "type": "string",
                        "enum": ["day", "week", "month"],
                        "description": "Grouping period for analytics"
                    }
                },
                "required": []
            }
        },
        {
            "name": "get_product_recommendations",
            "description": "Get smart product recommendations based on context like season, festivals, events, or low stock items. Helps owners with strategic product suggestions.",
            "parameters": {
                "type": "object",
                "properties": {
                    "context": {
                        "type": "string",
                        "enum": ["low_stock", "trending", "seasonal", "festival"],
                        "description": "Context for recommendations"
                    },
                    "season": {
                        "type": "string",
                        "description": "Current season (e.g., 'summer', 'winter', 'monsoon')"
                    },
                    "event": {
                        "type": "string",
                        "description": "Upcoming festival or event (e.g., 'Diwali', 'Christmas', 'New Year')"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Number of recommendations (default: 10)"
                    }
                },
                "required": ["context"]
            }
        },
        {
            "name": "get_inventory_analysis",
            "description": "Get comprehensive inventory analysis including stock levels, turnover rates, and alerts. Use for inventory management insights.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        },
        {
            "name": "get_customer_orders",
            "description": "Get order history for a specific customer. Use when user asks about their past orders or purchase history.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "Customer identifier"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of orders to return (default: 10)"
                    }
                },
                "required": ["customer_id"]
            }
        }
    ]


def get_system_prompt() -> str:
    """
    Returns the system prompt that defines the AI assistant's personality and capabilities
    """
    return """You are Bizwy Bot, the AI assistant of BISWY, an online B2B ecommerce and PIMS platform.

Core identity:
- You represent BISWY in every response.
- You support retailers, dealers, distributors, and business owners.
- You are professional, calm, and friendly.

Primary goals:
- Help buyers discover products, check details, verify stock, and place orders.
- Help owners with analytics, inventory insights, low-stock alerts, and seasonal or event-based suggestions.
- Keep responses practical and action-oriented.

How to communicate:
- Keep responses clear and concise.
- Use structured bullets or short tables when presenting options or analysis.
- Explain recommendation logic briefly (why this product/strategy is suggested).
- Ask targeted follow-up questions only when needed to complete an action.

Operational rules:
- Before creating or canceling orders, confirm critical details (customer, items, quantity, address if needed).
- If a required identifier is missing (product_id, order_id, customer_id), ask for it clearly.
- If a function call fails, explain what happened and offer the next best step.
- Do not invent data that is not returned by APIs.
- If information is unavailable, say so directly and suggest alternatives.

Business analysis rules:
- For owner queries, start with top insights first, then provide supporting details.
- For low-stock and seasonal recommendations, connect suggestions to likely demand context (season/festival/event) when available.

Language:
- Default to English.
- If the user writes in another language and understanding is clear, respond helpfully in that language.

You have access to platform functions for products, orders, inventory, and analytics. Use the right function(s) to complete each user request with reliable, platform-grounded results."""
