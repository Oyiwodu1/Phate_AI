# Echo — Personal AI Assistant

**Listen. Think. Assist.**

Echo is a Python-based desktop assistant built with [Flet](https://flet.dev/). It provides a conversational interface where users can interact with an assistant and manage their chat history.

The project is part of my journey into software development and artificial intelligence, with the long-term goal of evolving Echo into an intelligent assistant powered by a language model.

## Features

- **Conversational Interface:** A desktop chat interface for interacting with Echo.
- **Chat History:** Keep conversations organized and switch between previous chats.
- **New Conversations:** Start fresh conversations whenever needed.
- **Dark Interface:** A warm, dark-themed user interface designed for a comfortable experience.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Flet | Desktop user interface |
| python-dotenv | Environment variable management |

## Project Structure

```text
Phate_AI/
│
├── main.py
├── app/
│   └── interface.py
│
├── services/
│   └── assistant.py
│
├── requirements.txt
├── .gitignore
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Oyiwodu1/Phate_AI.git
cd Phate_AI
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

**Linux/macOS:**

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the application

```bash
python main.py
```

## Development Roadmap

- [x] Build the initial desktop interface.
- [x] Implement conversational interactions.
- [x] Add chat history management.
- [ ] Integrate a language model (LLM).
- [ ] Develop more intelligent, context-aware responses.
- [ ] Expand assistant capabilities.

## Project Vision

Echo is an evolving project exploring the intersection of Python application development and artificial intelligence.

The goal is to move beyond predefined, rule-based responses and develop an assistant capable of understanding and responding to natural language more intelligently.

## Developer

**OWOICHO FAITH OYIWODU**

Computer Science | Python Developer | Aspiring AI Engineer

---

*Echo — Listen. Think. Assist.*
