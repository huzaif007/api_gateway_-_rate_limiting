import time 
import redis
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

# setup and configuration
app = FastAPI(title="API Gateway and Rate Limiter")

# Connect to our docker redis container
redis_client = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

#token bucket configuration
BUCKET_CAPACITY = 5 #maximum burst of requests allowed
REFILL_RATE = 1.0 #how many tokens are added back per second

#token bucket logic
def check_rate_limit(ip_address: str):
    key = f"rate_limit:{ip_address}"
    current_time = time.time()
    
    #fetch the user's bucket from Redis 
    bucket = redis_client.hgetall(key)

    if not bucket:
        # First time seeing this user: give them a full bucket, minus the 1 they used
        tokens = BUCKET_CAPACITY - 1
        redis_client.hset(key, mapping={"tokens": tokens, "last_update": current_time})
        return True, tokens
        
    # if bucket exists parse the data
    tokens = float(bucket.get("tokens", 0))
    last_update = float(bucket.get("last_update", 0))

    # calculate how many tokens to add based on how much time has passed
    time_passed = current_time - last_update
    new_tokens = time_passed * REFILL_RATE

    # add new token but never exceed the bucket limit
    tokens = min(BUCKET_CAPACITY, tokens + new_tokens)

    if tokens >= 1:
        # user has enough tokens! consume 1 and save the new state to redis
        tokens -= 1
        redis_client.hset(key, mapping={"tokens": tokens, "last_update": current_time})
        return True, tokens
    else:
        # user is out of tokens. save the state and reject request
        redis_client.hset(key, mapping={"tokens": tokens, "last_update": current_time})
        return False, tokens


# 3. The Middleware (Gatekeeper)
@app.middleware("http")
async def rate_limiter_middleware(request: Request, call_next):
    # grab the user's ip address
    client_ip = request.client.host
    # check the bucket
    is_allowed, tokens_left = check_rate_limit(client_ip)

    if not is_allowed:
        # block the request: return http 429 (too many requests)
        return JSONResponse(
            status_code = 429,
            content={
                "error": "Rate Limit Exceeded",
                "message": "Your token bucket is empty. Please slow down"
            }
        )
    
    # allow the request, pass it to the actual route
    response = await call_next(request)

    # tell the user how many tokens they have left in the headers
    response.headers["X-RateLimit-Remaining"] = str(int(tokens_left))
    return response

# The routes
@app.get("/")
def secure_route():
    return {"message": "Success! You passed teh gateway shield"}

