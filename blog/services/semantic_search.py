import chromadb
from chromadb.utils.embedding_functions import OllamaEmbeddingFunction

client = chromadb.PersistentClient( #PersistentClient stores Chroma data on disk, so the vector collection persists across application restarts.
    path="./chroma_storage"          
)

embedding_function = OllamaEmbeddingFunction(
    model_name="nomic-embed-text",
    url="http://localhost:11434/api/embeddings",
)

collection = client.get_or_create_collection(
    name="blog_posts",
    embedding_function=embedding_function,
    metadata={"hnsw:space": "cosine"}
)

def index_post(post):
    tags = ", ".join(
        post.tags.values_list("name", flat=True)
    )

    document = f"""
    Title: {post.title}
    Tags: {tags}
    Content: {post.content}
    """
    collection.upsert(
        ids=[str(post.id)],
        documents=[document],
        metadatas=[{
            "post_id": post.id,
            "title": post.title
        }]
    )
'''What this function does
- Fetches the blog's tags.
- Combines title, tags and content.
- Sends the document to ChromaDB.
- Chroma's configured embedding function converts it into a vector.
- upsert() inserts it or updates it if the ID already exists.
We use the blog's Django ID as the Chroma ID. This ensures each 
blog has one corresponding entry in our collection.'''

def delete_post_from_index(post_id):
    collection.delete(
        ids=[str(post_id)]
    )