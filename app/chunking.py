
import re
from langchain_text_splitters import RecursiveCharacterTextSplitter


def get_splitter():
    return RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
        add_start_index=True
    )


def detect_headings(text: str):
    heading_pattern = re.compile(
        r"(?m)^\s*(?:"
        r"#{1,6}\s*(?P<markdown>.+?)"
        r"|(?P<numbered>\d+(?:\.\d+)*[.)]?\s+[A-Z][^\n]{1,100})"
        r"|(?P<uppercase>[A-Z][A-Z0-9 &:/()\-]{3,80})"
        r")\s*$"
    )

    headings = []

    for match in heading_pattern.finditer(text):
        heading = (
            match.group("markdown")
            or match.group("numbered")
            or match.group("uppercase")
        )

        headings.append({
            "position": match.start(),
            "section": heading.strip()
        })

    return headings


def split_text_with_metadata(text: str):
    headings = detect_headings(text)
    splitter = get_splitter()

    chunks = []
    positions = []
    sections = []

    if not headings:
        headings = [{"position": 0, "section": "General"}]

    if headings[0]["position"] > 0:
        headings.insert(
            0,
            {"position": 0, "section": "General"}
        )

    for i, heading in enumerate(headings):
        start = heading["position"]

        if i + 1 < len(headings):
            end = headings[i + 1]["position"]
        else:
            end = len(text)

        section_text = text[start:end]

        documents = splitter.create_documents(
            [section_text]
        )

        for document in documents:
            chunks.append(document.page_content)
            positions.append(
                start + document.metadata["start_index"]
            )
            sections.append(heading["section"])

    return chunks, positions, sections


def split_text(text: str):
    chunks, positions, sections = split_text_with_metadata(text)
    return chunks


def get_chunk_positions(text: str):
    chunks, positions, sections = split_text_with_metadata(text)
    return positions


def get_chunk_sections(text: str, positions: list[int]):
    chunks, detected_positions, sections = split_text_with_metadata(text)
    return sections
