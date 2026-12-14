import pytest

from core.intent_recognizer import IntentCategory, IntentRecognizer


def make_recognizer(threshold=0.5):
    recognizer = IntentRecognizer.__new__(IntentRecognizer)
    recognizer._embedding_enabled = True
    recognizer.threshold = threshold
    return recognizer


def vote(recognizer, llm, emb, pat):
    return recognizer._vote(
        {"intent": llm[0], "confidence": llm[1]},
        {"intent": emb[0], "confidence": emb[1]},
        {"intent": pat[0], "confidence": pat[1]},
    )


def test_pattern_cannot_refine_a_different_intent_group():
    intent, confidence, sources = vote(
        make_recognizer(),
        (IntentCategory.BILLING, 0.9),
        (IntentCategory.OTHER, 0.0),
        (IntentCategory.TECHNICAL_LOGIN, 0.5),
    )

    assert intent is IntentCategory.BILLING
    assert confidence == pytest.approx(0.63)
    assert "refined_by_pattern" not in sources


def test_coarse_and_fine_scores_choose_the_same_group_together():
    intent, confidence, sources = vote(
        make_recognizer(threshold=0.2),
        (IntentCategory.BILLING, 0.3),       # weighted score 0.21
        (IntentCategory.TECHNICAL_LOGIN, 0.9),  # weighted score 0.18
        (IntentCategory.TECHNICAL, 0.4),     # weighted score 0.04
    )

    assert intent is IntentCategory.TECHNICAL_LOGIN
    assert confidence == pytest.approx(0.22)
    assert "refined_by_pattern" not in sources


def test_pattern_can_still_refine_within_the_winning_group():
    intent, confidence, sources = vote(
        make_recognizer(),
        (IntentCategory.TECHNICAL, 0.8),
        (IntentCategory.OTHER, 0.0),
        (IntentCategory.TECHNICAL_LOGIN, 0.5),
    )

    assert intent is IntentCategory.TECHNICAL_LOGIN
    assert confidence == pytest.approx(0.61)
    assert sources["refined_by_pattern"] == pytest.approx(0.5)


@pytest.mark.parametrize(("message", "expected"), [
    ("我想在校园二手平台出售闲置教材，应该怎么做？", IntentCategory.QUERY),
    ("校园二手交易，面交怎样才安全？", IntentCategory.QUERY),
    ("怎么保护我的账户安全？", IntentCategory.ACCOUNT_SECURITY),
    ("想以500元出售自行车，怎么发布？", IntentCategory.QUERY),
    ("买的二手耳机有杂音，想申请退款", IntentCategory.REFUND),
    ("订单号 HH20261201，卖家一直不回复，请转人工客服。", IntentCategory.HUMAN_HANDOFF),
    ("校园二手平台登录失败，报错 401", IntentCategory.TECHNICAL_LOGIN),
    ("查询商品信息", IntentCategory.OTHER),
])
@pytest.mark.asyncio
async def test_campus_routing_when_llm_fails(monkeypatch, message, expected):
    from unittest.mock import AsyncMock

    monkeypatch.setenv("INTENT_EMBEDDING_PROVIDER", "local")
    monkeypatch.setenv("INTENT_EMBEDDING_ENABLED", "true")
    rec = IntentRecognizer("test")
    rec._llm_recognize = AsyncMock(return_value={
        "intent": IntentCategory.OTHER, "confidence": 0, "failed": True,
    })
    try:
        result = await rec.recognize(message)
        assert result.intent is expected
        assert result.embedding_source == "local-ngram"
    finally:
        await rec.client.close()


def test_strong_embedding_still_works_when_llm_fails():
    intent, confidence, _ = make_recognizer()._vote(
        {"intent": IntentCategory.OTHER, "confidence": 0, "failed": True},
        {"intent": IntentCategory.REFUND, "confidence": 0.92},
        {"intent": IntentCategory.QUERY, "confidence": 0.5},
    )
    assert intent is IntentCategory.REFUND
    assert confidence == pytest.approx(0.92)
