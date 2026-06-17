# 🚀 Quick Start Guide - RAG Document QA System

Get started with the RAG system in **5 minutes**!

## 📦 Installation (Choose One)

### Option 1: Google Colab (Recommended for Learning)
```
1. Open RAG_Document_QA_System.ipynb in Google Colab
2. Run cells in order
3. No setup needed - automatic installation!
```

### Option 2: Local Jupyter/Python
```bash
# Create virtual environment
python -m venv rag_env
source rag_env/bin/activate  # Windows: rag_env\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run notebook
jupyter notebook RAG_Document_QA_System.ipynb
```

### Option 3: Docker (Production)
```bash
# Build and run
docker-compose up --build

# Server runs at: http://localhost:8000
```

## 💻 Quick Usage

### In Jupyter/Python:
```python
# Run the notebook cells in order
# Models download automatically
# No configuration needed!

# At the end, ask questions:
result = rag_pipeline.answer_question("What is AI?")
print(result['answer'])
```

### FastAPI Server:
```bash
# Terminal 1: Start server
python app.py
# OR
uvicorn app:app --reload

# Terminal 2: Test API
bash test_api.sh

# Browser: http://localhost:8000/docs
```

## 📁 Project Structure
```
RAG_QA_System/
├── RAG_Document_QA_System.ipynb    ← Main notebook (run this!)
├── app.py                          ← FastAPI server
├── requirements.txt                ← Dependencies
├── README.md                       ← Full documentation
├── Dockerfile                      ← Docker image
├── docker-compose.yml              ← Docker compose
├── .env.example                    ← Configuration template
├── test_api.sh                     ← API testing script
└── data/                           ← Place PDFs here
```

## 🎯 5-Minute Workflow

### Step 1: Prepare Documents (1 min)
```bash
# Create data folder
mkdir -p data

# Add your PDF files
# Example: cp my_document.pdf data/
```

### Step 2: Run Notebook (3 min)
```
1. Open RAG_Document_QA_System.ipynb
2. Run all cells (Kernel → Restart and Run All)
3. Wait for model downloads (~2-3 minutes on first run)
```

### Step 3: Ask Questions (1 min)
```python
# In the final cell, type your questions:
result = rag_pipeline.answer_question("Your question here?")
print(result['answer'])
```

## 🔧 Configuration

Default settings work for most cases. To customize:

1. **Edit chunk size** (better context):
   ```python
   CONFIG['CHUNK_SIZE'] = 1000  # Larger chunks
   ```

2. **Retrieve more chunks**:
   ```python
   CONFIG['TOP_K'] = 5  # Get top 5 instead of 3
   ```

3. **Use larger LLM** (slower but better):
   ```python
   CONFIG['LLM_MODEL'] = 'google/flan-t5-large'
   ```

## 🧪 Testing

### Test the System:
```bash
# Run test queries in the notebook final cells
# Results show: answer, retrieved chunks, similarity scores
```

### Test the API:
```bash
# Start server first
python app.py

# In another terminal
bash test_api.sh
```

## 🐛 Troubleshooting

### Problem: Models not downloading
```python
# Manually download
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('all-MiniLM-L6-v2')
```

### Problem: Out of memory
```python
# Reduce batch size
CONFIG['BATCH_SIZE'] = 16  # From 32
```

### Problem: Slow on CPU
```
✓ This is expected - models run fine on CPU
✓ Each query takes ~1-3 seconds
✓ First query is slower due to model loading
```

### Problem: No documents indexed
```
→ Add PDFs to 'data' folder
→ Run process_documents() cell
```

## 📊 Example Output

### Query:
```
"What is machine learning?"
```

### Output:
```
Answer: 
Machine learning is a subset of artificial intelligence that enables 
computers to learn from data without being explicitly programmed. 
It uses algorithms to find patterns and make predictions...

Retrieved Chunks (with similarity):
[1] 0.8542 - "Machine learning is..."
[2] 0.7891 - "Learning algorithms..."
[3] 0.7123 - "Data-driven approaches..."
```

## ✨ Features Demonstrated

- ✅ PDF text extraction
- ✅ Semantic chunking
- ✅ Fast embedding search
- ✅ Context-aware answer generation
- ✅ Source attribution
- ✅ Similarity scoring
- ✅ Batch processing
- ✅ Index persistence
- ✅ FastAPI deployment
- ✅ Production-ready logging

## 🎓 Learning Path

1. **Basics**: Read notebook introduction
2. **Theory**: Understand each section
3. **Practice**: Modify parameters and observe changes
4. **Deploy**: Try FastAPI server
5. **Advanced**: Scale to larger documents/models

## 📚 Next Steps

1. **Add your documents**: Place PDFs in `data/` folder
2. **Customize**: Modify CONFIG variables
3. **Deploy**: Use `app.py` for production API
4. **Scale**: Use Pinecone/Weaviate for 1M+ documents
5. **Improve**: Add conversation memory or hybrid search

## 🌐 Useful Links

- **FAISS**: https://github.com/facebookresearch/faiss
- **Hugging Face**: https://huggingface.co/
- **LangChain**: https://langchain.readthedocs.io/
- **FastAPI**: https://fastapi.tiangolo.com/

## 💡 Pro Tips

1. **First run is slow**: Models download automatically (~1GB)
2. **Chunk size matters**: Adjust based on your documents
3. **Similarity threshold**: Use scores to judge confidence
4. **GPU acceleration**: Install `faiss-gpu` for 100x speedup
5. **Production use**: Save indexes with `IndexManager.save_index()`

## 🆘 Need Help?

1. Check README.md for detailed documentation
2. Review notebook cell explanations
3. Look at section titles in notebook for specific topics
4. See interview guide in Section 13 for common questions

---

**✨ Happy Learning! Your RAG system is ready to use! ✨**

For more details, see the main notebook and README.md
