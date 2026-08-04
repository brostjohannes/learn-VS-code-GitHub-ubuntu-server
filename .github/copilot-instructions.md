# Copilot Instructions for learn-VS-code-GitHub-ubuntu-server

## Project Overview

This is a **learning repository** for exploring VS Code, GitHub, and Ubuntu Server workflows. It contains shell script examples and exercises to practice bash scripting and version control fundamentals.

**Repository**: `brostjohannes/learn-VS-code-GitHub-ubuntu-server`  
**Primary Branch**: `main`  
**Default Editor**: VS Code (configured via `core.editor=code --wait`)

---

## Shell Scripts

The repository contains several shell script files for learning purposes:

### Running Shell Scripts

All shell scripts in this repository are executable bash scripts. To run them:

```bash
# Make executable (if not already)
chmod +x script_name.sh

# Execute
./script_name.sh
```

### Example Scripts

- **trial1.sh** - Basic bash script demonstrating:
  - Variable assignment and usage (e.g., `name="John"`)
  - Echo output with variables
  - Interactive user input with `read` command

When working with these scripts:
- Use meaningful variable names (avoid single letters except in loops)
- Include shebang (`#!/bin/bash`) at the top
- Add comments for non-obvious sections
- Test interactively before committing changes

---

## Python

Python scripts in this repository are used for learning and utility purposes.

### Running Python Scripts

```bash
# Run Python script
python3 script_name.py

# Run with arguments
python3 script_name.py arg1 arg2
```

### Python Conventions

- Use Python 3.8+ (configured as `python3`)
- File extension: `.py`
- Follow PEP 8 style guide for formatting
- Use virtual environments when managing dependencies:
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  pip install -r requirements.txt
  ```
- If a `requirements.txt` exists, use it for dependency management

### Common Patterns

- Use `if __name__ == "__main__":` for executable scripts
- Use type hints where appropriate (e.g., `def func(x: str) -> int:`)
- Prefer standard library before third-party packages for learning

---

## C++

C++ code in this repository is used for system-level learning and performance-critical exercises.

### Building C++ Code

If a Makefile exists:
```bash
make              # Build all targets
make clean        # Remove build artifacts
make run          # Build and run
```

If using CMake:
```bash
mkdir -p build
cd build
cmake ..
make
./executable_name
```

For single files (without build system):
```bash
g++ -std=c++17 -o output_name input_file.cpp
./output_name
```

### C++ Conventions

- File extensions: `.cpp` (source), `.h` (headers)
- Use C++17 standard or later
- Naming: `snake_case` for functions/variables, `PascalCase` for classes
- Always include necessary headers and avoid using `using namespace std;` in library code
- Compile with warnings enabled: `-Wall -Wextra`

### Compilation Flags

Recommended flags for learning/practice:
```bash
-std=c++17          # Use C++17 standard
-Wall -Wextra       # Enable compiler warnings
-O2                 # Optimization level 2
-g                  # Include debug symbols
```

---

## SQLite

SQLite databases are used for persistent data storage in learning projects.

### Working with SQLite Databases

```bash
# Open database
sqlite3 database_name.db

# Inside sqlite3 shell:
.tables              # List all tables
.schema              # Show table schemas
SELECT * FROM table; # Query data
.exit                # Exit
```

### Python + SQLite Integration

```python
import sqlite3

# Connect to database
conn = sqlite3.connect('database_name.db')
cursor = conn.cursor()

# Execute queries
cursor.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT)')
cursor.execute('INSERT INTO users (name) VALUES (?)', ('John',))
conn.commit()

# Query data
cursor.execute('SELECT * FROM users')
results = cursor.fetchall()

conn.close()
```

### SQLite Conventions

- Database files: `.db` or `.sqlite` extension
- Use parameterized queries to prevent SQL injection: `cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))`
- Always close connections: `conn.close()` or use context managers
- Keep schemas simple for learning purposes
- Document table schemas in comments or separate `.sql` files

---

## Whisper (Speech-to-Text)

Whisper is OpenAI's robust speech recognition model, used for transcribing audio.

### Installation

```bash
pip install openai-whisper
```

### Basic Usage

```bash
# Transcribe audio file
whisper audio.mp3

# With specific language
whisper audio.mp3 --language en

# Output transcription to text file
whisper audio.mp3 --output_format txt
```

### Python Integration

```python
import whisper

# Load model (first run downloads ~140MB)
model = whisper.load_model("base")  # Options: tiny, base, small, medium, large

# Transcribe
result = model.transcribe("audio.mp3")
print(result["text"])

# With language specification
result = model.transcribe("audio.mp3", language="en")
```

### Model Sizes (Speed vs Accuracy Trade-off)

| Model  | VRAM | Speed  | Accuracy |
|--------|------|--------|----------|
| tiny   | ~1GB | Fastest| Lowest   |
| base   | ~1GB | Fast   | Good     |
| small  | ~2GB | Medium | Better   |
| medium | ~5GB | Slow   | High     |
| large  | ~10GB| Slowest| Highest  |

### Common Patterns

- Use `tiny` or `base` for development/testing
- Supported audio formats: mp3, wav, m4a, flac, ogg
- Store transcriptions in SQLite for persistence
- Combine with Python scripts for batch processing

---

## Development Setup

### Prerequisites

- Bash shell
- Git (configured with user.name and user.email)
- GitHub CLI (`gh`) for repository operations
- VS Code (optional, but recommended)
- **Python 3.8+** for Python scripts
- **GCC/G++ or Clang** for C++ compilation
- **SQLite3** for database work
- **Whisper** (optional): `pip install openai-whisper`

### Environment Setup

```bash
# Python virtual environment
python3 -m venv venv
source venv/bin/activate  # On Linux/macOS
# source venv\Scripts\activate  # On Windows

# Install Python dependencies if requirements.txt exists
pip install -r requirements.txt

# For Whisper (if using speech-to-text)
pip install openai-whisper
```

### Verify Installation

```bash
# Check Python version
python3 --version

# Check C++ compiler
g++ --version

# Check SQLite
sqlite3 --version

# Check Whisper (if installed)
whisper --version
```

### Common Git Commands

```bash
# Stage changes
git add .

# Commit with message (include Co-authored-by trailer for AI contributions)
git commit -m "Description of changes" -m "Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>"

# Push to GitHub
git push origin main

# View commit history
git log --oneline -n 20
```

---

## Key Conventions

### File Naming

- Shell scripts use `.sh` extension
- Use lowercase with hyphens for multi-word filenames (e.g., `my-script.sh`)
- Learning/trial files may be prefixed with `trial` or `nano` (legacy from practice sessions)

### Bash Script Structure

1. **Shebang**: `#!/bin/bash` on first line
2. **Comments**: Explain purpose and key sections
3. **Variables**: UPPERCASE for constants, lowercase for regular variables
4. **Functions**: Declare before use, use descriptive names
5. **Input/Output**: Use `read` for user input, `echo` or `printf` for output

### Git Workflow

- Keep commits focused on single topics
- Use descriptive commit messages
- Push to `main` branch (currently configured as default)
- GitHub authentication is configured via `gh` CLI

---

## Learning Focus Areas

If adding new content to this repository, consider these learning objectives:

- **Bash Fundamentals**: Variables, loops, conditionals, functions
- **Text Processing**: grep, sed, awk, regular expressions
- **File Operations**: Creating, reading, editing files
- **Version Control**: Git workflows, commits, branching
- **Ubuntu/Linux**: System administration basics, permissions, processes
- **Python**: Data structures, file I/O, automation, scripting
- **C++**: Object-oriented programming, memory management, system calls, performance optimization
- **Databases**: SQLite schema design, CRUD operations, query optimization
- **Speech Processing**: Audio file handling, transcription workflows with Whisper, data persistence

---

## Additional Context

- The repository uses **CodeSight** for code analysis (see `.codesight/default.json`)
- Git LFS is configured for managing large files
- No specific build system or testing framework is in use (scripts are standalone)

---

## When Contributing

1. Keep scripts small and focused on teaching one concept
2. Test scripts in bash before committing
3. Add brief comments explaining what the script demonstrates
4. Update this file if adding new script categories or conventions

