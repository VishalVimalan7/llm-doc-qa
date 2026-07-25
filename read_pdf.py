from PyPDF2 import PdfReader

def read_pdf(file_path):
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    return text

if __name__ == "__main__":
    path = input("Enter path to your PDF file: ")
    content = read_pdf(path)
    print("\n--- Extracted text ---\n")
    print(content[:500])  # just print first 500 characters to check it worked