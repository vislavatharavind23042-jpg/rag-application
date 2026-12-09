from app.vector_db import create_collection, client

name = create_collection()

print("Collection:", name)

info = client.get_collection(name)

print("Payload indexes:")
print(info.payload_schema)