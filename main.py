
import ollama
import chromadb
import gradio as gr
import uuid

from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from pypdf import PdfReader
from io import BytesIO
from fastapi.responses import RedirectResponse


# ==========================================
# 1. CONFIGURATION
# ==========================================

app = FastAPI(title="Recipe Assistant API")

LLM_MODEL = "llama3.2:1b"
EMBED_MODEL = "nomic-embed-text"

client = chromadb.PersistentClient(
    path="./chroma_db"
)

collection = client.get_or_create_collection(
    name="recipe_collection"
)


# ==========================================
# 2. TEXT CHUNKING
# ==========================================

def split_text(text, chunk_size=500, overlap=100):

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


# ==========================================
# 3. EMBEDDING GENERATION
# ==========================================

def generate_embedding(text):

    response = ollama.embed(
        model=EMBED_MODEL,
        input=text
    )

    return response["embeddings"][0]


# ==========================================
# 4. PDF PROCESSING
# ==========================================

def process_pdf(pdf_bytes, filename):

    reader = PdfReader(BytesIO(pdf_bytes))

    extracted_text = ""

    for page in reader.pages:

        page_text = page.extract_text()

        if page_text:
            extracted_text += page_text + "\n"

    if not extracted_text.strip():
        raise ValueError("No readable text found in PDF")

    chunks = split_text(extracted_text)

    embeddings = [
        generate_embedding(chunk)
        for chunk in chunks
    ]

    ids = [
        str(uuid.uuid4())
        for _ in chunks
    ]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=[
            {"filename": filename}
            for _ in chunks
        ]
    )

    return {
        "message": "Recipe PDF uploaded successfully",
        "filename": filename,
        "total_pages": len(reader.pages),
        "total_chunks": len(chunks),
        "stored_in": "ChromaDB"
    }


# ==========================================
# 5. ASK RECIPE FUNCTION
# ==========================================

def get_recipe_answer(question):

    if not question.strip():
        raise ValueError("Question cannot be empty")

    if collection.count() == 0:
        raise ValueError("Please upload a recipe PDF first")

    question_embedding = generate_embedding(question)

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=min(3, collection.count())
    )

    documents = results["documents"][0]

    context = "\n\n".join(documents)

    prompt = f"""
    You are a Recipe Assistant.

    Answer using ONLY the information
    in the provided recipe context.

    If the answer is unavailable,
    say that it is not available
    in the uploaded recipe.

    Recipe Context:
    {context}

    Question:
    {question}

    Give a simple and clear answer.
    """

    response = ollama.chat(
        model=LLM_MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return {
        "question": question,
        "answer": response["message"]["content"],
        "retrieved_chunks": len(documents)
    }


# ==========================================
# 6. FASTAPI - UPLOAD ENDPOINT
# ==========================================

@app.post("/upload-recipe")
async def upload_recipe(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file"
        )

    try:

        pdf_bytes = await file.read()

        result = process_pdf(
            pdf_bytes,
            file.filename
        )

        return result

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ==========================================
# 7. FASTAPI - ASK ENDPOINT
# ==========================================

class RecipeQuestion(BaseModel):

    question: str


@app.post("/ask-recipe")
def ask_recipe(request: RecipeQuestion):

    try:

        return get_recipe_answer(request.question)

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ==========================================
# 8. GRADIO - UPLOAD FUNCTION
# ==========================================

def gradio_upload(pdf_file):

    if pdf_file is None:
        return "Please upload a recipe PDF."

    try:

        with open(pdf_file, "rb") as f:
            pdf_bytes = f.read()

        result = process_pdf(
            pdf_bytes,
            pdf_file.split("/")[-1].split("\\")[-1]
        )

        return (
            f"Upload Successful!\n\n"
            f"Filename: {result['filename']}\n"
            f"Total Pages: {result['total_pages']}\n"
            f"Total Chunks: {result['total_chunks']}\n"
            f"Stored In: {result['stored_in']}"
        )

    except Exception as e:

        return f"Error: {str(e)}"


# ==========================================
# 9. GRADIO - QUESTION FUNCTION
# ==========================================

def gradio_ask(question):

    try:

        result = get_recipe_answer(question)

        return result["answer"]

    except Exception as e:

        return f"Error: {str(e)}"


# ==========================================
# 10. GRADIO UI
# ==========================================

with gr.Blocks(
    theme=gr.themes.Soft(),
    title="Recipe Assistant"
) as demo:

    gr.Markdown(
        """
        # 🍲 Recipe Assistant

        ### Upload your recipe PDF and ask questions!

        Powered by FastAPI, Ollama, ChromaDB and RAG.
        """
    )

    with gr.Tab("📄 Upload Recipe"):

        pdf_input = gr.File(
            label="Upload Recipe PDF",
            file_types=[".pdf"],
            type="filepath"
        )

        upload_button = gr.Button(
            "Upload Recipe",
            variant="primary"
        )

        upload_output = gr.Textbox(
            label="Upload Status",
            lines=5
        )

        upload_button.click(
            fn=gradio_upload,
            inputs=pdf_input,
            outputs=upload_output
        )

    with gr.Tab("💬 Ask Questions"):

        question_input = gr.Textbox(
            label="Enter Your Question",
            placeholder="What are the ingredients for biryani?"
        )

        ask_button = gr.Button(
            "Ask Recipe Assistant",
            variant="primary"
        )

        answer_output = gr.Textbox(
            label="Recipe Answer",
            lines=8
        )

        ask_button.click(
            fn=gradio_ask,
            inputs=question_input,
            outputs=answer_output
        )

    gr.Markdown(
        """
        ---
        **Recipe Assistant | RAG Application**
        """
    )


# ==========================================
# 11. ROOT ENDPOINT
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Recipe Assistant API is running",
        "postman_upload": "/upload-recipe",
        "postman_question": "/ask-recipe",
        "gradio_ui": "/gradio"
    }


# ==========================================
# 12. MOUNT GRADIO INSIDE FASTAPI
# ==========================================

app = gr.mount_gradio_app(
    app,
    demo,
    path="/gradio"
)
