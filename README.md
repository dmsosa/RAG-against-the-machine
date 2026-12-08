This project vas developed as part of the 42 curriculum by _durisosa_

# R.A.G: 
`>>$ retrieval-augmented-generation`

# Curiousities

- Why "Agains the machine" ? :
Probably this project is called RAG: Against The Machine as a reference to "Rage Against the Machine" (often abbreviated as RATM or shortened to Rage), which was an **American rock band** formed in Los Angeles, California, in 1991. It consisted of Zack de la Rocha (vocals), Tim Commerford (bass), Tom Morello (guitar), and Brad Wilk (drums). They melded heavy metal, rap, punk rock, and funk with anti-authoritarian, anti-capitalist and revolutionary lyrics. As of 2010, they had sold more than 16 million records worldwide.

RAG project at 42

```mermaid
graph TD
    %% Styles
    classDef ingest fill:#BBDEFB,stroke:#1565C0,stroke-width:2px,color:black;
    classDef storage fill:#C8E6C9,stroke:#2E7D32,stroke-width:2px,color:black;
    classDef retrieval fill:#FFF9C4,stroke:#FBC02D,stroke-width:2px,color:black;
    classDef output fill:#E1BEE7,stroke:#6A1B9A,stroke-width:2px,color:black;

    %% Nodes
    Docs["Documents<br/>(PY/MD/TXT)"]:::ingest
    Chunker["Chunking Logic<br/>(Recursive Character)"]:::ingest
    
    VectorDB["Vector Store<br/>(FAISS/Chroma)"]:::storage
    Embed["Embedding Model<br/>(Text-Embedding-3)"]:::storage
    
    Query["User Query"]:::retrieval
    Retriever["Retrieval Method<br/>(Hybrid/Semantic)"]:::retrieval
    
    LLM["Generator LLM<br/>(Qwen)"]:::output
    Answer["Final Answer"]:::output

    %% Connections
    Docs --> Chunker
    Chunker --> Embed
    Embed --> VectorDB
    Query --> Retriever
    VectorDB -->|Context| Retriever
    Retriever --> LLM
    LLM --> Answer
```