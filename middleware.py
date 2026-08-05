from datetime import datetime, timedelta
from fastapi import HTTPException

# This stores how many times each IP address has visited us
rate_limit_store = {}

def check_rate_limit(client_ip: str):
    now = datetime.now()
    
    # If this is a new IP, add them to the store
    if client_ip not in rate_limit_store:
        rate_limit_store[client_ip] = []
    
    # Clean up: remove timestamps older than 1 minute
    rate_limit_store[client_ip] = [t for t in rate_limit_store[client_ip] if now - t < timedelta(minutes=1)]
    
    # Rule: Only 20 requests per minute per IP
    if len(rate_limit_store[client_ip]) >= 20:
        raise HTTPException(status_code=429, detail="Too many requests. Limit is 20 per minute.")
    
    # Add this request's timestamp to the list
    rate_limit_store[client_ip].append(now)