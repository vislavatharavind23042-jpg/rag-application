
from app.chunking import split_text_with_metadata

text = (
    "## 1. Introduction\n\n"
    + ("Solar energy is renewable and clean. " * 50)
    + "\n\n## 2. Working Principle\n\n"
    + ("Solar panels convert sunlight into electricity. " * 50)
    + "\n\n## 3. Applications\n\n"
    + ("Solar energy is used in homes and industries. " * 50)
)

chunks, positions, sections = split_text_with_metadata(text)

for i, (chunk, position, section) in enumerate(
    zip(chunks, positions, sections)
):
    print(f"\nChunk: {i}")
    print("Position:", position)
    print("Section:", section)
    print("Text:", chunk[:100])

print("\nTotal chunks:", len(chunks))
