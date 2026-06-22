"""Unit tests for token budget utilities."""

from app.utils.token_budget import estimate_tokens, get_token_budgets, enforce_token_budget


class TestEstimateTokens:
    def test_empty_string(self):
        assert estimate_tokens("") == 1

    def test_short_text(self):
        assert estimate_tokens("hello") >= 2

    def test_chinese_text(self):
        text = "你好世界，这是一个测试"
        assert estimate_tokens(text) >= 1


class TestGetTokenBudgets:
    def test_budgets_sum_to_max(self):
        budgets = get_token_budgets()
        total = sum(budgets.values())
        from app.config import settings
        assert total <= settings.MAX_CONTEXT_TOKENS


class TestEnforceTokenBudget:
    def test_short_text_within_budget(self):
        text = "Hello, world!"
        result = enforce_token_budget(text, 1000)
        assert result == text

    def test_long_text_truncated(self):
        text = "x" * 10000
        result = enforce_token_budget(text, 100)
        assert len(result) < len(text)
        assert "内容已截断" in result
