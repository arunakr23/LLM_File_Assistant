"""Beginner-friendly LLM file assistant.

This script shows how user queries are mapped to tool calls.
It supports:
- reading all resumes in a folder
- finding resumes by keyword
- creating a summary file for one resume

Note:
If Hugging Face token is available, we use model summarization.
If not, we use a simple fallback summary.
"""

from pathlib import Path
import os

from dotenv import load_dotenv
from huggingface_hub import InferenceClient

from fs_tools import list_files, read_file, search_in_file, write_file


# Load values from .env file.
load_dotenv()

# Read token from environment.
HF_TOKEN = os.getenv("HUGGINGFACEHUB_API_TOKEN")

# Create client only when token exists.
HF_CLIENT = InferenceClient(token=HF_TOKEN) if HF_TOKEN else None

RESUME_DIR = Path("resumes")
SUMMARY_DIR = Path("summaries")


def summarize_text(text: str) -> str:
    """Create summary using LLM if possible, otherwise fallback to first lines."""
    if HF_CLIENT:
        prompt = (
            "Summarize this resume in 4 bullet points focused on skills, experience, and education:\n\n"
            + text
        )
        try:
            output = HF_CLIENT.text_generation(
                prompt,
                max_new_tokens=200,
                temperature=0.2,
                return_full_text=False,
            )
            cleaned = output.strip()
            if cleaned:
                return cleaned
        except Exception:
            pass

    # Fallback summary if LLM is unavailable or call fails.
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return "\n".join(f"- {line}" for line in lines[:4])


def read_all_resumes() -> str:
    """Read and print content of all .txt resumes from the resumes folder."""
    files = list_files(str(RESUME_DIR), extension=".txt")

    if files and files[0].get("success") is False:
        return f"Error: {files[0]['error']}"

    if not files:
        return "No resume files found."

    blocks = []
    for file_info in files:
        result = read_file(file_info["filepath"])
        if result.get("success"):
            blocks.append(f"\n=== {file_info['filename']} ===\n{result['content']}")

    if not blocks:
        return "Could not read any resume files."

    return "\n".join(blocks)


def find_resumes_by_keyword(keyword: str) -> str:
    """Search keyword across all .txt resumes and return matching files."""
    files = list_files(str(RESUME_DIR), extension=".txt")

    if files and files[0].get("success") is False:
        return f"Error: {files[0]['error']}"

    if not keyword.strip():
        return "Keyword cannot be empty."

    report = [f'Resumes mentioning "{keyword}":']
    match_found = False

    for file_info in files:
        result = search_in_file(file_info["filepath"], keyword)
        if result.get("success") and result.get("match_count", 0) > 0:
            match_found = True
            snippet = result["matches"][0]["context"]
            report.append(f"- {file_info['filename']}: {snippet}")

    if not match_found:
        return f'No resumes found with keyword "{keyword}".'

    return "\n".join(report)


def create_summary_file(resume_filename: str) -> str:
    """Create summary file for one resume in summaries/ folder."""
    resume_path = RESUME_DIR / resume_filename

    read_result = read_file(str(resume_path))
    if not read_result.get("success"):
        return f"Error: {read_result.get('error')}"

    summary = summarize_text(read_result["content"])

    output_path = SUMMARY_DIR / f"{resume_path.stem}_summary.txt"
    write_result = write_file(str(output_path), summary)

    if not write_result.get("success"):
        return f"Error: {write_result.get('error')}"

    return f"Summary created: {output_path}"


def process_query(user_query: str) -> str:
    """Process user query and call appropriate tool function.

    Supported query patterns:
    - "read all resumes"
    - "find resumes mentioning <keyword>"
    - "create summary file for <filename>"
    """
    q = user_query.lower().strip()

    if "read all resumes" in q:
        return read_all_resumes()

    if "find resumes mentioning" in q:
        keyword = q.split("find resumes mentioning", 1)[1].strip()
        return find_resumes_by_keyword(keyword)

    if "create summary file for" in q:
        marker = "create summary file for"
        start = q.find(marker) + len(marker)
        filename = user_query[start:].strip()
        return create_summary_file(filename)

    return (
        "I did not understand. Try one of these:\n"
        "1) Read all resumes\n"
        "2) Find resumes mentioning Python\n"
        "3) Create summary file for john_doe.txt"
    )


def main() -> None:
    """Run command-line loop."""
    print("Beginner Resume File Assistant")
    print("Type 'exit' to quit.\n")

    while True:
        query = input("You: ").strip()

        if query.lower() in {"exit", "quit"}:
            print("Assistant: Goodbye!")
            break

        answer = process_query(query)
        print(f"Assistant: {answer}\n")


if __name__ == "__main__":
    main()
