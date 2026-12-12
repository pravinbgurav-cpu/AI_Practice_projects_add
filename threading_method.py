import os,time,random
from dotenv import load_dotenv
from qdrant_client import QdrantClient

from concurrent.futures import ThreadPoolExecutor,as_completed


load_dotenv()

qudrant = QdrantClient(
    url=os.getenv("QDRANT_URL"),

    api_key=os.getenv("QDRANT_API_KEY"),

    timeout=60
)

collection = os.getenv("QDRANT_COLLECTION")

WORKERS=20
vector_size = 64
N__SEARCH=50
# 
# rng=random.Random(123)

def one_search():
    rng=random.Random(123)
    q = [rng.random() for _ in range(vector_size)]
    return qudrant.query_points(
        collection_name=collection,query=q,limit=5)

t0 = time.perf_counter()
out=[None]*N__SEARCH
with ThreadPoolExecutor(max_workers=WORKERS) as executor:
    futures = [executor.submit(one_search) for _ in range(N__SEARCH)]
    for fur in as_completed(futures):
        out[futures.index(fur)] = fur.result()

t1 = time.perf_counter()
print(f"Time taken for {N__SEARCH} searches with {WORKERS} workers: {t1 - t0} seconds")
