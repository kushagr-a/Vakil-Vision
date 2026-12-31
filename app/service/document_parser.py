import os
from typing import TypedDict
from PyPDF2 import PdfReader


class ExtractedDocument(TypedDict):
    text: str
    page_count: str
    word_count: str


# Extract text from a text file.
def extract_text_from_text(file_path: str) -> ExtractedDocument:
    """
    Extracts text from a text file.

    Args:
        file_path (str): The path to the text file.
    Returns:
        str: The extracted text from the text file.
    """
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            text = file.read()
        return {"text": text.strip(), "page_count": "1", "word_count": str(len(text.split()))}
    except Exception as e:
        print(f"Error extracting text from text file: {e}")
        raise e


# Extract text from a PDF file.
def extract_text_from_pdf(pdf_path: str) -> ExtractedDocument:
    """
    Extracts text from a PDF file.

    Args:
        pdf_path (str): The path to the PDF file.
    Returns:
        str: The extracted text from the PDF file.
    """
    try:
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            text += (page.extract_text() or "") + "\n"
        return {"text": text.strip(), "page_count": str(len(reader.pages)), "word_count": str(len(text.split()))}
    except Exception as e:
        print(f"Error extracting text from PDF file: {e}")
        raise



# Extract text from a file.
def extract_text(file_path: str) -> ExtractedDocument:
    """
    Extracts text from a file.

    Args:
        file_path (str): The path to the file.

    Returns:
        str: The extracted text from the file.
    """
    try:
        ext = os.path.splitext(file_path)[1].lower()  # Get the file extension and convert it to lowercase

        if ext == ".pdf":
            return extract_text_from_pdf(file_path)
        if ext == ".txt":
            return extract_text_from_text(file_path)
        else:
            raise ValueError(f"Unsupported file type: {ext}. Only PDF and TXT files are supported.")

    except Exception as e:
        print(f"Error extracting text from file: {e}")
        raise e