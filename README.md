# Echo — Personal AI Assistant

**Listen. Think. Assist.**

Echo is a Python desktop assistant built with [Flet](https://flet.dev/) and powered by the OpenAI API. It is designed to be a warm, practical companion for thinking, learning, writing, and getting things done.

## Current features

- **Real AI conversations:** Echo uses an OpenAI language model instead of hardcoded keyword responses.
- **Conversation context:** Each request includes the messages in the active conversation so Echo can follow the discussion.
- **Persistent chat history:** Conversations are stored locally in SQLite and remain available after restarting the app.
- **Chat management:** Start a new conversation, switch between previous conversations, and delete conversations.
- **Warm Intelligence interface:** A dark, warm-brown interface with cream and yellow accents.

## Project structure

```text
Phate_AI/
├── app/
│   └── interface.py
├── services/
│   ├── assistant.py
│   └── storage.py
├── data/                 # Created automatically; local database is not committed
├── .env.example
├── .gitignore
├── main.py
└── requirements.txt
```

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/Oyiwodu1/Phate_AI.git
cd Phate_AI
```

### 2. Create and activate a virtual environment

**Windows PowerShell**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux/macOS**

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure your API key

Copy `.env.example` to a new file named `.env` in the project root. Open `.env` and replace the placeholder with your own OpenAI API key:

```env
OPENAI_API_KEY=your_actual_api_key
OPENAI_MODEL=gpt-4.1-mini
```

Keep the key private. The real `.env` file is ignored by Git and must never be committed, pushed, or pasted into chats. API usage is billed separately by OpenAI and is not included in a ChatGPT subscription.

### 5. Run Echo

```bash
python main.py
```

## Data and privacy

- Chat history is stored locally in `data/echo.db` using SQLite.
- The database is created automatically the first time Echo runs.
- Conversation messages are sent to the OpenAI API when you chat with Echo.
- Your API key stays in your local `.env` file; it is not stored in the source code.
- Deleting a conversation in the app removes it from the local database.

## Roadmap

- [x] Build the desktop chat interface.
- [x] Replace hardcoded replies with an OpenAI-powered assistant.
- [x] Send conversation context with each request.
- [x] Persist chat history locally.
- [x] Add conversation switching and deletion.
- [ ] Add dedicated Projects, Tasks, and Notes workspaces.
- [ ] Add optional user-controlled long-term memory.
- [ ] Add tests, packaging, and automated build checks.

## Developer

**OWOICHO FAITH OYIWODU**

Computer Science Graduate | Python Developer | Aspiring AI Engineer

---

*Echo — Listen. Think. Assist.*
