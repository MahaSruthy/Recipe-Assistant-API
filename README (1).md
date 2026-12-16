# 🍲 Indian Vegetarian Recipe Assistant

An AI-powered Recipe Assistant built using **FastAPI, Ollama, ChromaDB,
and Gradio**. This project allows users to upload PDF documents
containing Indian vegetarian recipes and ask questions about
ingredients, cooking methods, and preparation steps.

The application uses **Retrieval-Augmented Generation (RAG)** to
retrieve relevant information from uploaded recipe PDFs and generate
context-based answers using a local Large Language Model (LLM).

## 🚀 Features

-   Upload recipe PDF documents.
-   Extract text from PDFs using PyPDF.
-   Split extracted text into smaller chunks.
-   Generate text embeddings using Ollama.
-   Store embeddings in ChromaDB.
-   Retrieve relevant recipe information using similarity search.
-   Generate answers using Ollama LLM.
-   Test APIs using Postman.
-   Interact with the application through a Gradio interface.
-   Run FastAPI and Gradio using a single application.

## 🛠️ Technologies Used

  Technology   Purpose
  ------------ ------------------------------------
  Python       Programming Language
  FastAPI      Backend API development
  PyPDF        PDF text extraction
  Ollama       Local LLM and embedding generation
  ChromaDB     Vector database
  Gradio       User interface
  Postman      API testing

## 🧠 Models Used

-   **LLM Model:** `llama3.2:1b`
-   **Embedding Model:** `nomic-embed-text`

## 📂 Project Structure

``` text
Indian-Recipe-Assistant/
│
├── main.py
├── requirements.txt
├── README.md
├── Indian_Vegetarian_Recipes.pdf
└── chroma_db/
```

*Note: The ChromaDB folder is generated automatically when the
application runs. You generally should not upload the database folder to
GitHub.*

## ⚙️ Installation and Setup

### 1. Clone the Repository

``` bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Indian-Recipe-Assistant
```

### 2. Create a Virtual Environment

``` bash
python -m venv venv
```

Activate the environment on Windows:

``` bash
venv\Scripts\activate
```

### 3. Install Dependencies

``` bash
pip install -r requirements.txt
```

### 4. Install and Start Ollama

Download Ollama from: https://ollama.com/

Pull the required models:

``` bash
ollama pull llama3.2:1b
ollama pull nomic-embed-text
```

Make sure Ollama is running before starting the application.

### 5. Run the Application

``` bash
uvicorn main:app --reload
```

## 🌐 Application URLs

  Application        URL
  ------------------ ------------------------------
  FastAPI Home       http://127.0.0.1:8000
  Swagger API Docs   http://127.0.0.1:8000/docs
  Gradio Interface   http://127.0.0.1:8000/gradio

## 📤 API Endpoints

### 1. Upload Recipe PDF

**Method:** `POST`\
**Endpoint:** `/upload-recipe`

**URL:**

``` text
http://127.0.0.1:8000/upload-recipe
```

**Postman request:**

-   Select **Body → form-data**.
-   Set the key to `file`.
-   Change the key type from **Text** to **File**.
-   Select an Indian vegetarian recipe PDF and click **Send**.

**Purpose:** Extracts recipe information from the uploaded PDF,
generates embeddings, and stores the information in ChromaDB.

### 2. Ask Recipe Questions

**Method:** `POST`\
**Endpoint:** `/ask-recipe`

**URL:**

``` text
http://127.0.0.1:8000/ask-recipe
```

**Request body:**

``` json
{
  "question": "What are the ingredients required for Vegetable Biryani?"
}
```

**Purpose:** Retrieves relevant recipe information from ChromaDB and
generates an answer using the Ollama LLM.

## 💬 Sample Questions

1.  What are the ingredients required for Vegetable Biryani?
2.  How to prepare Plain Dosa?
3.  What is the cooking time for Paneer Masala?
4.  How to prepare Chana Masala?
5.  What are the ingredients required for Palak Paneer?
6.  How to make Vegetable Sambar?
7.  List all the recipes available in the uploaded PDF.

## 🔄 Working Architecture

``` text
       Recipe PDF Upload
               |
               v
         FastAPI Endpoint
               |
               v
         PyPDF Extraction
               |
               v
          Text Chunking
               |
               v
       Ollama Embeddings
               |
               v
           ChromaDB
               |
               v
        User Question
               |
               v
      Question Embedding
               |
               v
      Similarity Search
               |
               v
       Relevant Chunks
               |
               v
        Ollama LLM
               |
               v
        Final Answer
```

## 🧪 Testing

The API endpoints can be tested using:

-   **Postman:** Upload PDF files and submit questions.
-   **Swagger UI:** Test FastAPI endpoints.
-   **Gradio:** Interact with the Recipe Assistant through a web
    interface.

## 🎯 Expected Outcome

The application provides an interactive AI-powered recipe assistant that
answers questions about uploaded Indian vegetarian recipe documents
using retrieved information.

## 🔮 Future Enhancements

-   Support multiple recipe PDF documents.
-   Add recipe category filtering.
-   Provide ingredient-based recipe recommendations.
-   Add multilingual recipe support.
-   Improve conversational memory.
-   Deploy the application online.

## 👩‍💻 Author

**Maha Sruthy K N**\
Computer Science and Engineering

------------------------------------------------------------------------

⭐ If you find this project useful, feel free to star the repository!
