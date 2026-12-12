# reset_setup.py
import os, random, time
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams, PointStruct

load_dotenv()

URL = os.getenv("QDRANT_URL")
KEY = os.getenv("QDRANT_API_KEY")
COLLECTION = os.getenv("QDRANT_COLLECTION", "demo_threads_vs_seq")

if not URL or not KEY:
    raise ValueError("Missing QDRANT_URL or QDRANT_API_KEY in .env")

qdrant = QdrantClient(url=URL, api_key=KEY, timeout=240)

VECTOR_SIZE = 64
N_POINTS = 5000
BATCH = 200  # if timeout, set 100

# 1) DELETE collection if exists (fresh start)
if qdrant.collection_exists(COLLECTION):
    print("Deleting old collection:", COLLECTION)
    qdrant.delete_collection(COLLECTION)

# 2) CREATE collection
print("Creating collection:", COLLECTION)
qdrant.create_collection(
    collection_name=COLLECTION,
    vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
)

# 3) INSERT dummy vectors in batches
print("Uploading dummy vectors...")
rng = random.Random(42)

t0 = time.perf_counter()
uploaded = 0

for start in range(1, N_POINTS + 1, BATCH):
    end = min(start + BATCH - 1, N_POINTS)
    points = []
    for i in range(start, end + 1):
        vec = [rng.random() for _ in range(VECTOR_SIZE)]
        points.append(PointStruct(id=i, vector=vec, payload={"tag": "demo"}))

    qdrant.upsert(collection_name=COLLECTION, points=points)
    uploaded = end
    print("Uploaded:", uploaded, "/", N_POINTS)

dt = time.perf_counter() - t0
print("✅ Fresh setup done in", round(dt, 2), "sec")