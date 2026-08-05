import asyncio
import time
from datetime import datetime
import httpx
from cachetools import TTLCache

# Caching: Save results for 60 seconds
cache = TTLCache(maxsize=100, ttl=60)

# Concurrency: Only check 5 websites at the exact same time
semaphore = asyncio.Semaphore(5)

async def audit_url(url: str, request_id: str):
    start_time = time.time()
    
    try:
        # Fetch the website with a 5-second timeout
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(url, follow_redirects=True)
            response_time = (time.time() - start_time) * 1000  # Convert to milliseconds
            
            return {
                "request_id": request_id,
                "url": url,
                "status_code": response.status_code,
                "response_time_ms": round(response_time, 2),
                "is_reachable": True,
                "cached": False,
                "timestamp": datetime.now().isoformat()
            }
            
    except httpx.TimeoutException:
        # If the website takes longer than 5 seconds
        return {
            "request_id": request_id,
            "url": url,
            "status_code": 408,
            "response_time_ms": 5000,
            "is_reachable": False,
            "cached": False,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception:
        # If anything else goes wrong (website is broken)
        return {
            "request_id": request_id,
            "url": url,
            "status_code": 500,
            "response_time_ms": 0,
            "is_reachable": False,
            "cached": False,
            "timestamp": datetime.now().isoformat()
        }