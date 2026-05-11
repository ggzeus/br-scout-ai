from agent.memory import SimpleHashEmbeddingFunction


def test_simple_hash_embedding_function_exposes_chroma_metadata() -> None:
    embedding_fn = SimpleHashEmbeddingFunction()

    assert embedding_fn.name() == "br-scout-simple-hash"
    assert embedding_fn.get_config()["dimensions"] == 64


def test_simple_hash_embedding_function_returns_vectors() -> None:
    embedding_fn = SimpleHashEmbeddingFunction()
    vectors = embedding_fn(["observacao tatica", "pressao alta"])

    assert len(vectors) == 2
    assert len(vectors[0]) == 64
    assert len(vectors[1]) == 64


def test_simple_hash_embedding_function_supports_query_embedding() -> None:
    embedding_fn = SimpleHashEmbeddingFunction()
    vector = embedding_fn.embed_query("pressao alta")

    assert len(vector) == 64
