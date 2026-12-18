
import os
import nbformat
from pypdf import PdfReader


def extract_pdf_text(file_path):
    """Extract text from a PDF report."""

    try:
        reader = PdfReader(file_path)

        pages_text = []

        for page in reader.pages:
            text = page.extract_text() or ""
            pages_text.append(text)

        return "\n".join(pages_text)

    except Exception as error:
        return f"PDF extraction error: {error}"


def extract_notebook_content(file_path):
    """Extract markdown and code from a Jupyter notebook."""

    try:
        notebook = nbformat.read(
            file_path,
            as_version=4
        )

        markdown_cells = []
        code_cells = []
        output_cells = []

        for cell in notebook.cells:

            if cell.cell_type == "markdown":
                markdown_cells.append(cell.source)

            elif cell.cell_type == "code":
                code_cells.append(cell.source)

                for output in cell.get("outputs", []):
                    if "text" in output:
                        output_cells.append(output["text"])

                    elif "data" in output:
                        data = output["data"]

                        if "text/plain" in data:
                            output_cells.append(
                                data["text/plain"]
                            )

        return {
            "markdown": "\n".join(markdown_cells),
            "code": "\n".join(code_cells),
            "outputs": "\n".join(output_cells)
        }

    except Exception as error:
        return {
            "error": str(error)
        }


def extract_student_files(student_folder):
    """Extract content from all supported student files."""

    extracted_data = []

    for root, dirs, files in os.walk(student_folder):

        dirs[:] = [
            folder for folder in dirs
            if folder != ".ipynb_checkpoints"
        ]

        for filename in files:

            file_path = os.path.join(root, filename)

            if filename.lower().endswith(".pdf"):

                content = extract_pdf_text(file_path)

                extracted_data.append({
                    "file": file_path,
                    "type": "PDF",
                    "content": content
                })

            elif filename.lower().endswith(".ipynb"):

                content = extract_notebook_content(file_path)

                extracted_data.append({
                    "file": file_path,
                    "type": "Notebook",
                    "content": content
                })

    return extracted_data
