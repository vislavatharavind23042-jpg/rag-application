
from app.chunking import split_text, get_chunk_positions

text = (
    "Solar energy is renewable and clean. "
    "Wind energy generates electricity using turbines. "
    "Hydropower uses flowing water. "
) * 30

chunks = split_text(text)
positions = get_chunk_positions(text)

for i, (chunk, position) in enumerate(zip(chunks, positions)):
    print(f"\nChunk {i}")
    print("Position:", position)
    print("Text:", chunk[:100])

print("\nTotal chunks:", len(chunks))
