
from app.vector_db import test_connection

result = test_connection()

print("Qdrant connected successfully!")
print("Existing collections:", result.collections)
