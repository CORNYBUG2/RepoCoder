# Simple Retrieval + Basic Functions

# "Database"
data = {
    "add": "Addition means combining two numbers",
    "subtract": "Subtraction means removing one number from another",
    "multiply": "Multiplication is repeated addition"
}

# Basic math functions
def add(a, b):
    return a + b

def subtract(a, b):
    return a - b

# Retrieval function
def retrieve(query):
    query = query.lower()
    results = []

    for key in data:
        if key in query:
            results.append((key, data[key]))

    return results

# Simple Retrieval System (Keyword-based)

# Step 1: Sample "database"
documents = {
    1: "Machine learning is a subset of artificial intelligence",
    2: "Python is widely used for data science",
    3: "Neural networks are inspired by the human brain",
    4: "Retrieval systems fetch relevant information"
}

# Step 2: Basic preprocessing
def preprocess(text):
    return text.lower().split()

# Step 3: Retrieval function (naive keyword matching)
def retrieve(query, docs):
    query_tokens = preprocess(query)
    scores = {}

    for doc_id, content in docs.items():
        content_tokens = preprocess(content)
        
        # count common words
        common = set(query_tokens) & set(content_tokens)
        scores[doc_id] = len(common)

    # sort by relevance (highest score first)
    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return ranked

# Step 4: Main execution
if __name__ == "__main__":
    query = "machine learning in python"
    
    results = retrieve(query, documents)
    
    print("Query:", query)
    print("\nTop Results:")
    
    for doc_id, score in results:
        if score > 0:
            print(f"Doc {doc_id} (Score: {score}): {documents[doc_id]}")

# Main
if __name__ == "__main__":
    query = "how to add numbers"
    
    # retrieval
    info = retrieve(query)
    
    print("Query:", query)
    print("Retrieved Info:", info)

    # function usage
    print("Add Result:", add(5, 3))
    print("Subtract Result:", subtract(10, 4))