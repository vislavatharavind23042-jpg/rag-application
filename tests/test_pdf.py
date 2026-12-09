
from app.pdf_reader import extract_text_from_pdf

pdf_path = "sample.pdf"

text = extract_text_from_pdf(pdf_path)

print("Extracted PDF Text:")
print(text)
print("\nTotal Characters:", len(text))
