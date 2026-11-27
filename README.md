# VoiceNotesQA – AI-Powered Personal Voice Notes Assistant

## 1. Project Overview

VoiceNotesQA is an AI-powered personal note-taking and retrieval application that allows users to store, manage, and retrieve personal information using natural language.

The application uses Google's Gemini API to understand user queries and ChromaDB as a persistent vector database to store and retrieve notes.

Users can interact with the application through a simple Streamlit interface to save information, search existing notes, update records, and manage their personal notebook.

The main objective of VoiceNotesQA is to make personal information management easier, faster, and more intelligent through natural-language interaction.

## 2. Key Features

- **Natural Language Interaction:** Communicate with the application using everyday language.
- **Save Notes:** Store personal information, reminders, events, dates, and important details.
- **Semantic Search:** Retrieve relevant notes using meaning-based search rather than relying only on exact keyword matches.
- **AI-Powered Answers:** Generate answers based on information retrieved from the saved notes.
- **Automatic Note Updates:** Modify existing notes through natural-language instructions.
- **View All Notes:** Display all stored notes with their saved timestamps.
- **Delete Notes:** Remove unwanted notes through the All Notes interface.
- **Note Counting:** View the total number of saved notes.
- **Persistent Storage:** Store notes in ChromaDB so that information remains available after restarting the application.
- **Duplicate Detection:** Prevent exact duplicate notes from being saved.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive web application interface |
| Google Gemini API | Natural-language understanding and AI responses |
| ChromaDB | Persistent vector database |
| Embeddings | Semantic representation and retrieval of notes |
| UUID | Unique identification of notes |
| Python-dotenv / Environment Variables | Secure configuration management |

## 4. Project Architecture

VoiceNotesQA follows a modular architecture in which different Python files handle specific responsibilities.

### Main Components

- **app.py:** Handles the Streamlit interface, chat interaction, navigation, and application workflow.
- **core.py:** Manages AI operations, intent classification, note extraction, search-query processing, and automatic note updates.
- **ledger.py:** Acts as the transaction-management layer connecting the application with database operations.
- **db.py:** Handles ChromaDB initialization and database operations such as saving, searching, updating, listing, deleting, and counting notes.
- **prompts.py:** Contains the prompts used to guide Gemini's AI operations.
- **config.py:** Stores application configuration, AI model settings, and API configuration.
- **voice.py:** Contains voice-related functionality.

### Application Workflow

1. The user enters a natural-language message through the Streamlit interface.
2. The system identifies the user's intent.
3. Depending on the intent, the application performs the appropriate operation.
4. Gemini is used for AI-based understanding, extraction, and response generation where required.
5. ChromaDB stores and retrieves the notes.
6. The application displays the result to the user.

## 5. Supported Operations

| Operation | Description |
|---|---|
| SAVE | Extract and store new personal notes |
| SEARCH | Retrieve relevant notes and answer questions |
| UPDATE | Modify existing notes using natural-language instructions |
| LIST | Display all saved notes |
| COUNT | Display the total number of saved notes |
| DELETE | Delete selected notes through the All Notes page |

## 6. Installation and Setup

### Prerequisites

- Python 3.10 or later
- Google Gemini API key
- Internet connection
- Visual Studio Code or another Python-compatible IDE

### Step 1: Clone or Download the Project

Download the project and open the VoiceNotesQA folder in your terminal or IDE.

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

### Step 3: Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Configure the API Key

Create a `.env` file in the project root directory and add:

```env
GEMINI_API_KEY=your_actual_gemini_api_key
```

Replace the placeholder with your own Gemini API key.

Make sure that `.env` is included in `.gitignore` and never upload your API key publicly.

### Step 6: Run the Application

```bash
streamlit run app.py
```

The application will open in your default web browser.

## 7. Example Usage

### Saving a Note

**User:**
"Remember that my final project submission is on 5 December."

**Application:**
"Note saved successfully!"

### Searching for Information

**User:**
"When is my final project submission?"

**Application:**
"Your final project submission is due on 5 December."

### Updating a Note

**User:**
"Change my final project submission date to 6 December."

**Application:**
"Your note has been updated successfully!"

### Counting Notes

**User:**
"How many notes do I have?"

**Application:**
Displays the total number of saved notes.

### Viewing and Deleting Notes

Users can navigate to the All Notes page to view their saved information, edit individual notes, or delete unwanted records.

## 8. Database Management

VoiceNotesQA uses ChromaDB's PersistentClient to maintain a persistent local database.

The database is stored inside:

```text
data/
└── chroma_db/
```

Each note contains:

- A unique note ID
- The stored note text
- A saved timestamp
- An updated timestamp when applicable

Semantic retrieval and keyword matching are combined to improve the relevance of search results.

## 9. Testing and Validation

The application has been tested for its primary functionalities, including:

- Saving new notes.
- Retrieving saved notes.
- Updating existing notes.
- Listing all saved notes.
- Counting stored records.
- Deleting selected notes.
- Checking semantic search quality.

Testing is performed using individual Python test scripts and manual interaction through the Streamlit interface.

## 10. Future Enhancements

Potential future improvements include:

- Full voice-based interaction using speech-to-text and text-to-speech.
- Improved natural-language intent recognition.
- Enhanced retrieval accuracy and ranking.
- User authentication and personalized notebooks.
- Exporting notes into different file formats.
- Improved handling of ambiguous queries.
- Advanced note organization using categories and tags.

## 11. Conclusion

VoiceNotesQA demonstrates how Generative AI and vector databases can be combined to build an intelligent personal information management system.

By integrating Google's Gemini API, ChromaDB, and Streamlit, the application provides a natural-language interface for storing, retrieving, updating, and managing personal notes.

The project highlights the practical application of AI-powered natural-language processing, semantic search, persistent storage, and modular software development.

---

**Project Name:** VoiceNotesQA  
**Project Type:** AI-Powered Personal Notes Assistant  
**Programming Language:** Python  
**AI Model Provider:** Google Gemini  
**Database:** ChromaDB  
**Interface:** Streamlit