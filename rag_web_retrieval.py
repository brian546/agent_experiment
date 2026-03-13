from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_community.document_loaders import WebBaseLoader
from langchain_community.vectorstores import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate
from transformers import AutoTokenizer

# List of URLs to retrieve documents from 
urls = [ "https://lilianweng.github.io/posts/2023-06-23-agent/", "https://lilianweng.github.io/posts/2023-03-15-prompt-engineering/", "https://lilianweng.github.io/posts/2023-10-25-adv-attack-llm/" ] 
# urls = [f"https://example.com/page{i}" for i in range(1, 100)]

docs = [WebBaseLoader(url).load() for url in urls]
docs_list = [item for sublist in docs for item in sublist]

# Split documents for improved retrieval
# defalt encoding name = "gpt2
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen3-Embedding-8B")

text_splitter = RecursiveCharacterTextSplitter.from_huggingface_tokenizer(
    tokenizer,
    chunk_size=250,
    chunk_overlap=0,
)

doc_splits = text_splitter.split_documents(docs_list)

vectorstore = Chroma.from_documents(
    documents=doc_splits,
    collection_name="rag-chroma",
    embedding = OllamaEmbeddings(model='qwen3-embedding:latest'),
)

retriver = vectorstore.as_retriever()


# Set up prompt and model
prompt = ChatPromptTemplate.from_template("""
    Use the following context to answer the question concisely: 
    Question: {question} 
    Context: {context} 
    Answer:
""")

model = ChatOllama(model="qwen2.5:7b-instruct")
rag_chain = (prompt | model | Str)