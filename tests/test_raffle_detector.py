"""
Tests for raffle detection logic (no external dependencies required).
"""

import pytest

from monitor.raffle_detector import detect_raffle, is_raffle


class TestDetectRaffle:
    def test_returns_list_for_empty_string(self):
        assert detect_raffle("") == []

    def test_returns_list_for_none_like_empty(self):
        """Calling detect_raffle with a whitespace-only string also returns []."""
        assert detect_raffle("   ") == []

    def test_detects_raffle_keyword(self):
        assert "raffle" in detect_raffle("Big raffle today!")

    def test_detects_giveaway_keyword(self):
        assert "giveaway" in detect_raffle("Enter the giveaway now!")

    def test_detects_win_keyword(self):
        assert "win" in detect_raffle("You could win a prize!")

    def test_detects_airdrop_keyword(self):
        assert "airdrop" in detect_raffle("Free airdrop for all holders")

    def test_case_insensitive(self):
        assert "raffle" in detect_raffle("RAFFLE STARTING SOON")
        assert "raffle" in detect_raffle("Raffle Starting Soon")

    def test_no_match_returns_empty_list(self):
        assert detect_raffle("Hello, how are you today?") == []

    def test_multiple_keywords_detected(self):
        keywords = detect_raffle("Big giveaway raffle, win a prize!")
        assert "giveaway" in keywords
        assert "raffle" in keywords
        assert "win" in keywords
        assert "prize" in keywords

    def test_lucky_draw_multi_word(self):
        assert "lucky draw" in detect_raffle("Join our lucky draw event!")

    def test_chinese_raffle_keyword(self):
        assert "抽奖" in detect_raffle("参与我们的抽奖活动")

    def test_partial_word_not_matched(self):
        # "winning" should not match keyword "win" as a whole word
        result = detect_raffle("winning strategy")
        assert "win" not in result


class TestIsRaffle:
    def test_true_for_raffle_message(self):
        assert is_raffle("Huge giveaway starting now!") is True

    def test_false_for_regular_message(self):
        assert is_raffle("Good morning everyone") is False

    def test_false_for_empty_string(self):
        assert is_raffle("") is False
