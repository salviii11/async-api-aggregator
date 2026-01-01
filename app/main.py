import time
import asyncio
import logging
import httpx

from fastapi import FastAPI
from pydantic import BaseModel

# ---------------- LOGGING CONFIG ----------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger(__name__)

# ---------------- FASTAPI APP ----------------
app = FastAPI(title="Async Third-Party API Aggregator")

# ---------------- REQUEST MODEL ----------------
class FetchRequest(BaseModel):
    num_requests: int = 100

THIRD_PARTY_API = "https://jsonplaceholder.typicode.com/posts/1"

# ---------------- ASYNC API CALL ----------------
async def fetch_api(client, index):
    start_time = time.perf_counter()
    try:
        response = await client.get(THIRD_PARTY_API)
        elapsed = time.perf_counter() - start_time
        logger.info(
            f"Request {index} | Status: {response.status_code} | Time: {elapsed:.2f}s"
        )
        return response.status_code
    except Exception as e:
        logger.error(f"Request {index} failed: {e}")
        return None

# ---------------- ENDPOINT ----------------
@app.post("/start-fetch")
async def start_fetch(request: FetchRequest):
    overall_start = time.perf_counter()

    async with httpx.AsyncClient() as client:
        tasks = [
            fetch_api(client, i + 1)
            for i in range(request.num_requests)
        ]
        results = await asyncio.gather(*tasks)

    total_time = time.perf_counter() - overall_start

    successful = sum(1 for r in results if r == 200)
    failed = request.num_requests - successful

    return {
        "message": f"All {request.num_requests} API calls completed.",
        "total_time_taken": f"{total_time:.2f} seconds",
        "successful_calls": successful,
        "failed_calls": failed
    }
