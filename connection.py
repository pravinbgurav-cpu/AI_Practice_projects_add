from qdrant_client import QdrantClient 
import os 
from dotenv import load_dotenv 

load_dotenv() 

client = QdrantClient( 
    url=os.getenv("QDRANT_URL"), 
    api_key=os.getenv("QDRANT_API_KEY"), 
) 
# Create a new collection with 64 dimensions 
client.create_collection( 
    collection_name=os.getenv("QDRANT_COLLECTION"), 
    vectors_config={"size": 64, "distance": "Cosine"} 
) 
    # Verify collections 
print(client.get_collections())



# client = QdrantClient( url=os.getenv("QDRANT_URL"), 
# api_key=os.getenv("QDRANT_API_KEY"), ) 
# #  client.delete_collection("demo_Test")
# # print(client.get_collections())
# # Create a collection 
# client.create_collection( collection_name=os.getenv("QDRANT_COLLECTION"), 
# vectors_config={"size": 64, "distance": "Cosine"} 
# )
# print(client.get_collections())
# # adjust size to your vector dimension )
# # client.create_collection( 
# #     collection_name=os.getenv("QDRANT_COLLECTION"), 
# #     vectors_config={"size": 64, "distance": "Cosine"} 
# # )