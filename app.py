import os,time,random
from dotenv import load_dotenv
from qdrant_client import QdrantClient

load_dotenv()

qudrant = QdrantClient(
    url=os.getenv("QDRANT_URL"),   
    api_key=os.getenv("QDRANT_API_KEY"),
    timeout=60
)

collection = os.getenv("QDRANT_COLLECTION")

vector_size = 64
N__SEARCH=80

rng=random.Random(123)

def one_search():
    q = [rng.random() for _ in range(vector_size)]
    return qudrant.query_points(
        collection_name=collection,query=q,limit=5)


t0 = time.perf_counter()
out=[one_search() for _ in range(N__SEARCH)]
t1 = time.perf_counter()
print(f"Time taken for {N__SEARCH} searches: {t1 - t0} seconds")