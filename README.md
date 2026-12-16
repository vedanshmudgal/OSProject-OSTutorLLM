# OSTutorLLM v2.0

### An AI-Powered Operating Systems Learning Assistant

OSTutorLLM is an intelligent learning assistant designed to help students understand Operating Systems concepts through Large Language Models (LLMs) and Retrieval-Augmented Generation (RAG).

Instead of relying solely on an LLM's general knowledge, OSTutorLLM retrieves relevant information from curated academic materials to generate context-aware and course-focused responses.

### Why OSTutorLLM?

Understanding Operating Systems requires more than memorizing definitions. Students need explanations grounded in their academic material, along with the ability to ask follow-up questions and maintain conversational context.

OSTutorLLM aims to make this learning process more interactive, accessible, and intelligent.

### Key Highlights

- Hybrid Retrieval-Augmented Generation (RAG).
- TF-IDF and BM25-based document retrieval.
- Reciprocal Rank Fusion for combining retrieval results.
- Groq API integration with Qwen 3.6 27B.
- Context-aware conversational memory.
- Off-topic question detection.
- Offline fallback functionality.
- Dedicated evaluation framework.

---
## Application Screenshots

### Main Interface
The OSTutorLLM chat interface with configurable retrieval settings and conversational learning.

![Main Interface](screenshots/main-interface.png)

### API Documentation
FastAPI Swagger documentation showcasing the backend endpoints.

![API Documentation](screenshots/api-documentation.png)

### RAG in Action
A sample Operating Systems question demonstrating LLM-generated answers with retrieved academic context and source references.

![RAG Demonstration](screenshots/rag-demonstration.png)
**Built with Python, FastAPI, RAG and LLM technologies.**
## Tech Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | FastAPI |
| LLM Provider | Groq |
| Language Model | Qwen 3.6 27B |
| Retrieval Methods | TF-IDF, BM25 |
| Hybrid Ranking | Reciprocal Rank Fusion (RRF) |
| Dense Retrieval | BGE (Optional) |
| Architecture | Retrieval-Augmented Generation (RAG) |

## Core Functionalities

### 1. Hybrid Retrieval Pipeline
Combines multiple retrieval techniques to identify relevant information from Operating Systems learning materials.

### 2. Context-Aware Responses
Maintains conversation history to support follow-up questions and more coherent interactions.

### 3. Source-Grounded Learning
Uses retrieved academic content to provide answers relevant to the learning material.

### 4. Off-Topic Detection
Identifies questions outside the intended Operating Systems domain.

### 5. Offline Fallback
Supports answering using locally available academic material without depending entirely on external LLM services.

### 6. Evaluation Framework
Includes dedicated evaluation datasets to assess retrieval performance and response quality.

---

## System Architecture

OSTutorLLM follows a Retrieval-Augmented Generation workflow:

1. **User Query:** The student submits an Operating Systems question.
2. **Query Processing:** The question is processed for information retrieval.
3. **Document Retrieval:** TF-IDF and BM25 retrieve relevant chunks from the academic knowledge base.
4. **Hybrid Ranking:** Reciprocal Rank Fusion combines and ranks retrieval results.
5. **Context Construction:** Relevant retrieved information and conversation history are prepared.
6. **LLM Generation:** The Groq API connects to Qwen 3.6 27B to generate a contextual response.
7. **Response Delivery:** The generated answer is returned to the user through the application.

## Evaluation

The project includes a dedicated evaluation framework with:

- 48 Operating Systems evaluation questions.
- 10 off-topic questions.
- Retrieval performance evaluation.
- RAG versus non-RAG response evaluation.

## Running the Project

### Prerequisites
- Python installed.
- Required Python dependencies.
- Groq API key for LLM-powered responses.

### Setup

**1. Clone the repository**

```bash
git clone https://github.com/vedanshmudgal/OSProject-OSTutorLLM.git
```

**2. Navigate to the project directory**

```bash
cd OSProject-OSTutorLLM
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure environment variables**

Create your `.env` file using the provided `.env.example` and configure your Groq API key.

**5. Start the application**

```bash
run.bat
```

**6. Access the application**

Open `http://localhost:8000` in your browser.

## Future Improvements

- Enhanced retrieval accuracy.
- Expanded academic knowledge base.
- More comprehensive evaluation.
- Additional interactive learning features.

---

## Author

**Vedansh Mudgal**

B.Tech Computer Science and Engineering

GitHub: [@vedanshmudgal](https://github.com/vedanshmudgal)

---

*An academic project exploring the practical integration of Large Language Models, Retrieval-Augmented Generation and backend development.*
## Customizing the Knowledge Base

OSTutorLLM supports adding custom academic learning materials.

1. Place PDF, Markdown or TXT files inside the appropriate folder under `data/raw/`.
2. Run the preprocessing pipeline:

```bash
python preprocess.py
```

3. Restart the application to use the updated knowledge base.

## Evaluation Report

The project also supports generating an evaluation report containing retrieval and LLM response metrics.

After running the evaluation pipeline, the report can be regenerated using the report-generation script included in the repository.
## System Architecture

OSTutorLLM follows a Hybrid Retrieval-Augmented Generation (RAG) architecture to generate context-aware answers using curated Operating Systems learning materials.
<img width="1008" height="2152" alt="image" src="https://github.com/user-attachments/assets/3bad49c2-efd1-475b-859e-6f94af780310" />

