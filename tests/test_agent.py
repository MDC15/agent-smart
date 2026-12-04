import pytest

from smart_plugin.agent import SmartAgent


@pytest.fixture()
def agent() -> SmartAgent:
    return SmartAgent()


def test_list_tools_lists_all_five(agent):
    tools = agent.list_tools()
    for name in ("smart_guard", "smart_cache", "smart_chunk", "smart_vector", "smart_token"):
        assert name in tools


def test_unknown_plugin_raises(agent):
    with pytest.raises(ValueError, match="Khong co plugin"):
        agent.call("does_not_exist", {})


def test_token_detects_vietnamese(agent):
    vietnamese = agent._token("Đây là đoạn văn tiếng Việt có dấu")
    english = agent._token("This is a short English sentence")

    assert vietnamese["is_vietnamese"] is True
    assert english["is_vietnamese"] is False
    assert vietnamese["tokens_est"] >= 1
    assert english["tokens_est"] >= 1


def test_chunk_makes_progress_with_large_overlap(agent):
    result = agent._chunk("word " * 200, chunk_size=50, overlap=999)

    assert result["count"] > 1
    assert all(chunk for chunk in result["chunks"])
    assert all(len(chunk) <= 50 for chunk in result["chunks"])


def test_chunk_prefers_sentence_boundaries(agent):
    text = "First sentence. Second sentence. Third sentence."
    chunks = agent._chunk(text, chunk_size=20, overlap=0)["chunks"]

    assert chunks[0].endswith(". ")
    assert "".join(chunks) == text


def test_cache_is_case_and_space_insensitive(agent):
    agent.cache_save("Hello   World", "answer")

    hit = agent._cache("  hello world  ")
    miss = agent._cache("something else")

    assert hit == {"hash": hit["hash"], "hit": True, "cached_answer": "answer"}
    assert miss["hit"] is False
    assert miss["cached_answer"] is None


def test_cache_evicts_old_entries(agent):
    agent.CACHE_LIMIT = 2
    agent.cache_save("one", 1)
    agent.cache_save("two", 2)
    agent.cache_save("three", 3)

    assert agent._cache("one")["hit"] is False
    assert agent._cache("three")["hit"] is True


def test_vector_returns_best_matches_first(agent):
    result = agent._vector(
        query=[1.0, 0.0],
        documents=[[0.0, 1.0], [1.0, 0.0], [0.9, 0.1]],
        top_k=2,
    )

    assert [item["index"] for item in result["top_k"]] == [1, 2]
    assert result["top_k"][0]["score"] == 1.0


def test_guard_truncates_long_prompt(agent):
    prompt = "This is a sentence. " * 500
    result = agent._guard(prompt, max_tokens=20)

    assert result["ok"] is False
    assert len(result["truncated_prompt"]) < len(prompt)
    assert result["tokens_est"] > 20


def test_guard_warns_about_email(agent):
    result = agent._guard("Contact me at someone@example.com", max_tokens=4000)

    assert result["ok"] is True
    assert "email" in result["reason"]
