# Student RAG -- Academic Regulations Question Answering System

## 1. Overview

Student RAG is a question-answering chatbot developed as an
undergraduate project. It helps students find information about
undergraduate academic regulations at Shahrood University of Technology.

The system uses **Retrieval-Augmented Generation (RAG)**. When a student
asks a question, it searches the academic regulations for relevant
information and sends the retrieved text to a language model. The model
then creates an answer based on that information.

The main purpose of the project is to make academic regulations easier
and faster for students to access and understand.

## 2. Main Features

-   Answering students' questions using the academic regulations.
-   Searching documents using semantic similarity.
-   Generating answers with a Large Language Model (LLM).
-   Showing references to the source documents when available.
-   Keeping conversation history to support follow-up questions.
-   Using student-related context to answer relevant personal questions.
-   Evaluating chatbot answers with a set of 50 frequently asked
    questions.
-   Showing evaluation scores and overall performance results.

## 3. How the System Works

The system follows these main steps:

1.  **Document processing:** Text is extracted from the academic
    regulation documents and prepared for search.
2.  **Information retrieval:** When a question is received, the system
    searches the vector database for relevant text sections.
3.  **Answer generation:** The retrieved information is provided to the
    language model along with the question.
4.  **Response display:** The generated answer is shown to the student,
    with source references when available.
5.  **Conversation context:** Relevant conversation history and student
    information can be used to support follow-up questions.

The chatbot is designed to answer based on the available academic
documents. If the documents do not contain enough information, the
answer may be limited.

## 4. Answer Evaluation

A separate evaluation section is included to measure the quality of the
chatbot's answers.

-   A set of 50 questions is used to test the chatbot.
-   Reference answers are prepared based on the academic regulations.
-   The chatbot's answers are compared with the reference answers.
-   A local language model is used to score answers based on evaluation
    criteria.
-   Evaluation results are saved and can be reviewed or evaluated again.
-   A dashboard displays evaluation results and performance metrics.

The overall score is calculated from the percentages of the applicable
evaluation criteria. If all required criteria have not yet been
evaluated, the system displays a partial average instead of a final
overall score.

This evaluation provides an estimate of the chatbot's performance on the
selected questions. It does not guarantee that every possible answer
will be correct.

## 5. Technology Stack

The project uses the following technologies:

-   **Python** -- Main programming language.
-   **Flask** -- Web application framework.
-   **PyMuPDF** -- Extracting text from PDF documents.
-   **Sentence Transformers** -- Creating text embeddings for semantic
    search.
-   **ChromaDB** -- Storing and searching document vectors.
-   **Ollama** -- Running language models locally.
-   **Large Language Models (LLMs)** -- Generating and evaluating
    answers.
-   **SQLite** -- Storing application data.
-   **HTML, CSS, and JavaScript** -- Building the user interface.

## 6. Project Structure

The project is organized into folders for documents, application code,
and evaluation data. The exact files may change during development.

``` text
student-rag/
├── data/
│   ├── raw/
│   ├── processed/
│   └── vector_db/
├── src/
│   ├── web/
│   └── evaluation/
├── templates/
├── static/
├── tests/
├── requirements.txt
└── README.md
```

### Main Directories and Files

-   `data/raw/`: Original academic regulation documents.
-   `data/processed/`: Extracted and processed document text.
-   `data/vector_db/`: Vector database used for semantic search.
-   `src/`: Main Python application code.
-   `src/web/`: Web-related functions and response generation.
-   `src/evaluation/`: Functions used to evaluate chatbot answers and
    calculate metrics.
-   `templates/`: HTML templates for the web pages.
-   `static/`: CSS and JavaScript files.
-   `tests/`: Test scripts.
-   `requirements.txt`: Required Python packages.

## 7. Installation

### Requirements

-   Python installed on your computer.
-   Ollama installed and running locally.
-   The language models used by the project downloaded in Ollama.

### 1. Create a Virtual Environment

``` powershell
python -m venv .venv
```

### 2. Activate the Virtual Environment

``` powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

``` powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Prepare the Language Models

Make sure Ollama is running and download the models configured in the
project. For example, if the project is configured to use `gemma3:4b`:

``` powershell
ollama pull gemma3:4b
```

The model names must match the configuration in the project.

### 5. Run the Application

Run the Flask application using the project's main application file. For
example, if the entry point is `app.py`:

``` powershell
python app.py
```

Then open the local address shown in the terminal in your web browser.

## 8. Academic Regulations Source

The system uses academic regulations published by Shahrood University of
Technology.

[Shahrood University of Technology -- Academic
Regulations](https://shahroodut.ac.ir/fa/download.php?id=1111174984)

## 9. Project Status

This project was developed as an undergraduate academic project. Its
main functions include document-based question answering, conversation
context, and evaluation of chatbot responses.

## 10. License

This project is developed for educational and academic purposes.

