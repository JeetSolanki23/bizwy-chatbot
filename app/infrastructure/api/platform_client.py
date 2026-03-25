"""
Platform API Client
Handles all communication with the PIMS/Ecommerce platform APIs
"""
from typing import Dict, Any, Optional, List
import httpx
from config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class PlatformAPIClient:
    """HTTP client for platform API integration"""
    
    def __init__(self):
        """Initialize the API client with configuration"""
        self.base_url = settings.platform_api_base_url.rstrip('/')
        self.api_key = settings.platform_api_key
        self.timeout = settings.platform_api_timeout
        
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=self.timeout,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "User-Agent": "Bizwy-Chatbot/1.0"
            }
        )
        logger.info(f"Platform API client initialized for {self.base_url}")
    
    async def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        json: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Make an HTTP request to the platform API
        
        Args:
            method: HTTP method (GET, POST, PUT, DELETE, etc.)
            endpoint: API endpoint path
            params: Query parameters
            json: Request body
            
        Returns:
            API response as dictionary
        """
        try:
            response = await self.client.request(
                method=method,
                url=endpoint,
                params=params,
                json=json
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error: {e.response.status_code} - {e.response.text}")
            raise
        except httpx.RequestError as e:
            logger.error(f"Request error: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in API request: {e}")
            raise
    
    # ============== Product APIs ==============
    
    async def search_products(
        self,
        query: Optional[str] = None,
        category: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        in_stock: Optional[bool] = None,
        limit: int = 10,
        offset: int = 0
    ) -> Dict[str, Any]:
        """
        Search for products with filters
        
        Args:
            query: Search query
            category: Product category
            min_price: Minimum price filter
            max_price: Maximum price filter
            in_stock: Filter by stock availability
            limit: Maximum number of results
            offset: Pagination offset
            
        Returns:
            Product search results
        """
        params = {
            "limit": limit,
            "offset": offset
        }
        if query:
            params["q"] = query
        if category:
            params["category"] = category
        if min_price is not None:
            params["min_price"] = min_price
        if max_price is not None:
            params["max_price"] = max_price
        if in_stock is not None:
            params["in_stock"] = in_stock
        
        logger.info(f"Searching products with params: {params}")
        return await self._request("GET", "/products", params=params)
    
    async def get_product_details(self, product_id: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific product
        
        Args:
            product_id: Product identifier
            
        Returns:
            Product details
        """
        logger.info(f"Fetching product details for ID: {product_id}")
        return await self._request("GET", f"/products/{product_id}")
    
    async def get_product_stock(self, product_id: str) -> Dict[str, Any]:
        """
        Get stock information for a product
        
        Args:
            product_id: Product identifier
            
        Returns:
            Stock information
        """
        logger.info(f"Fetching stock info for product ID: {product_id}")
        return await self._request("GET", f"/products/{product_id}/stock")
    
    async def get_low_stock_products(
        self,
        threshold: int = 10,
        category: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get products with low stock levels
        
        Args:
            threshold: Stock threshold
            category: Optional category filter
            
        Returns:
            List of low stock products
        """
        params = {"threshold": threshold}
        if category:
            params["category"] = category
        
        logger.info(f"Fetching low stock products with threshold: {threshold}")
        return await self._request("GET", "/products/low-stock", params=params)
    
    # ============== Order APIs ==============
    
    async def create_order(self, order_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a new order
        
        Args:
            order_data: Order details including items, customer info, etc.
            
        Returns:
            Created order details
        """
        logger.info(f"Creating order: {order_data}")
        return await self._request("POST", "/orders", json=order_data)
    
    async def get_order_status(self, order_id: str) -> Dict[str, Any]:
        """
        Get status of an existing order
        
        Args:
            order_id: Order identifier
            
        Returns:
            Order status details
        """
        logger.info(f"Fetching order status for ID: {order_id}")
        return await self._request("GET", f"/orders/{order_id}")
    
    async def update_order(self, order_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update an existing order
        
        Args:
            order_id: Order identifier
            updates: Fields to update
            
        Returns:
            Updated order details
        """
        logger.info(f"Updating order {order_id} with: {updates}")
        return await self._request("PUT", f"/orders/{order_id}", json=updates)
    
    async def cancel_order(self, order_id: str, reason: Optional[str] = None) -> Dict[str, Any]:
        """
        Cancel an existing order
        
        Args:
            order_id: Order identifier
            reason: Cancellation reason
            
        Returns:
            Cancellation confirmation
        """
        data = {"reason": reason} if reason else {}
        logger.info(f"Cancelling order: {order_id}")
        return await self._request("POST", f"/orders/{order_id}/cancel", json=data)
    
    # ============== Analytics APIs ==============
    
    async def get_sales_analytics(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        group_by: str = "day"
    ) -> Dict[str, Any]:
        """
        Get sales analytics data
        
        Args:
            start_date: Start date (ISO format)
            end_date: End date (ISO format)
            group_by: Grouping period (day, week, month)
            
        Returns:
            Sales analytics data
        """
        params = {"group_by": group_by}
        if start_date:
            params["start_date"] = start_date
        if end_date:
            params["end_date"] = end_date
        
        logger.info(f"Fetching sales analytics: {params}")
        return await self._request("GET", "/analytics/sales", params=params)
    
    async def get_product_recommendations(
        self,
        context: str,
        season: Optional[str] = None,
        event: Optional[str] = None,
        limit: int = 10
    ) -> Dict[str, Any]:
        """
        Get product recommendations based on context
        
        Args:
            context: Context for recommendations (e.g., 'low_stock', 'trending')
            season: Current season
            event: Upcoming event/festival
            limit: Number of recommendations
            
        Returns:
            Product recommendations
        """
        params = {
            "context": context,
            "limit": limit
        }
        if season:
            params["season"] = season
        if event:
            params["event"] = event
        
        logger.info(f"Fetching product recommendations: {params}")
        return await self._request("GET", "/analytics/recommendations", params=params)
    
    async def get_inventory_analysis(self) -> Dict[str, Any]:
        """
        Get comprehensive inventory analysis
        
        Returns:
            Inventory analysis data
        """
        logger.info("Fetching inventory analysis")
        return await self._request("GET", "/analytics/inventory")
    
    # ============== Customer APIs ==============
    
    async def get_customer_info(self, customer_id: str) -> Dict[str, Any]:
        """
        Get customer information
        
        Args:
            customer_id: Customer identifier
            
        Returns:
            Customer details
        """
        logger.info(f"Fetching customer info for ID: {customer_id}")
        return await self._request("GET", f"/customers/{customer_id}")
    
    async def get_customer_orders(
        self,
        customer_id: str,
        limit: int = 10
    ) -> Dict[str, Any]:
        """
        Get order history for a customer
        
        Args:
            customer_id: Customer identifier
            limit: Maximum number of orders
            
        Returns:
            Customer order history
        """
        params = {"limit": limit}
        logger.info(f"Fetching orders for customer: {customer_id}")
        return await self._request("GET", f"/customers/{customer_id}/orders", params=params)
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()
        logger.info("Platform API client closed")
