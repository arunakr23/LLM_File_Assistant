# LLM File Assistant 

This project demonstrates **tool calling with an LLM-style assistant** for resume files.

## What this project does

The assistant can:
1. Read all resumes in the `resumes` folder
2. Find resumes mentioning a keyword (example: Python)
3. Create a summary file for a specific resume

Core tools are implemented in `fs_tools.py`:
- `read_file(filepath)`
- `list_files(directory, extension=None)`
- `write_file(filepath, content)`
- `search_in_file(filepath, keyword)`

Assistant logic is in `llm_file_assistant.py`.

---

## Project structure

- `fs_tools.py` → file tool functions
- `llm_file_assistant.py` → query routing + tool calls
- `resumes/` → sample resume files
- `summaries/` → generated summary files
- `requirements.txt` → Python dependencies

---

## Setup (Windows PowerShell)

### 1) Activate virtual environment

```powershell
.\venv\Scripts\Activate.ps1
```

### 2) Install dependencies

```powershell
pip install -r requirements.txt
```

### 3) (Optional) Add Hugging Face token in `.env`

```env
HUGGINGFACEHUB_API_TOKEN=your_token_here
```

If token is not provided, the app still works using fallback summary logic.

---

## Run the assistant

```powershell
python llm_file_assistant.py
```

You will see a prompt:

```text
You:
```

Type `exit` to quit.

---

## Demo queries (for assignment video)

Use these exact queries:

1. `Read all resumes`
2. `Find resumes mentioning Python`
3. `Create summary file for john_doe.txt`

After query 3, verify output file exists:
- `summaries/john_doe_summary.txt`

---

## Example: test without interactive mode

```powershell
python -c "from llm_file_assistant import process_query; print(process_query('Read all resumes'))"
python -c "from llm_file_assistant import process_query; print(process_query('Find resumes mentioning Python'))"
python -c "from llm_file_assistant import process_query; print(process_query('Create summary file for john_doe.txt'))"
```

---

## Implementation Details

### Part A: Core File System Tools
Implemented in `fs_tools.py`:
- Read TXT/PDF/DOCX with metadata + error handling
- List files with extension filter + metadata
- Write file with auto-directory creation
- Case-insensitive keyword search with context snippets

### Part B: LLM Integration
Implemented in `llm_file_assistant.py`:
- User query to tool-call routing
- Integration with Hugging Face client (optional token)
- Fallback logic so app works without model access

---

