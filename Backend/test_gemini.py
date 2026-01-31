from rag import collection


print("📦 Checking Chroma collection...")

print("Collection name:", collection.name)
print("Number of documents:", collection.count())

# Show some stored docs
results = collection.get(limit=5)
print("Sample docs:", results)
