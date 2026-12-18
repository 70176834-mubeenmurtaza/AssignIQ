
from pypdf import PdfReader
import re


def clean_page_text(page_text):
    """
    Remove repeated PDF headers and footers.
    """

    cleaned_lines = []

    for line in page_text.splitlines():

        line = line.strip()

        if not line:
            continue

        if "Introduction to Artificial Intelligence (AI-101)" in line:
            continue

        if "The University of Lahore" in line and "Page" in line:
            continue

        cleaned_lines.append(line)

    return "\n".join(cleaned_lines)


def extract_assignment_text(uploaded_file):
    """
    Extract clean text and page-wise content
    from assignment PDF.
    """

    try:

        reader = PdfReader(uploaded_file)

        pages = []
        full_text = []

        for page_number, page in enumerate(reader.pages, start=1):

            page_text = page.extract_text() or ""

            page_text = clean_page_text(page_text)

            pages.append({
                "page_number": page_number,
                "text": page_text
            })

            full_text.append(page_text)

        combined_text = "\n".join(full_text)

        return {
            "success": True,
            "total_pages": len(reader.pages),
            "full_text": combined_text,
            "pages": pages
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }


def identify_task_sections(full_text):
    """
    Identify all nine assignment tasks.
    Stop C3 before common assignment requirements.
    """

    pattern = (
        r"(?im)^\s*Task\s+([ABC][123])\s*[|—-]*\s*"
        r"([^\n]+)"
    )

    matches = list(re.finditer(pattern, full_text))

    task_sections = []

    for index, match in enumerate(matches):

        task_id = match.group(1).upper()
        start = match.start()

        if index + 1 < len(matches):
            end = matches[index + 1].start()
        else:
            end = len(full_text)

        # Find common requirements after the actual C3 heading
        if task_id == "C3":

            remaining_text = full_text[match.end():]

            common_pattern = (
                r"(?im)^\s*5\s+Requirements\s+Common\s+to\s+Every\s+Task\b"
            )

            common_match = re.search(
                common_pattern,
                remaining_text
            )

            if common_match:
                end = match.end() + common_match.start()

        requirements_text = full_text[start:end].strip()

        task_sections.append({
            "task_id": task_id,
            "title": match.group(2).strip(),
            "requirements_text": requirements_text
        })

    return task_sections
