# tests/misc/test_seasonal.py

from flyshell import misc
from flyshell.misc import seasonal

from datetime import date


class _FakeDate(date):
    _mock_today = date(2026, 6, 15)

    @classmethod
    def today(cls):
        return cls._mock_today


def _set_today(monkeypatch, mock_day: date):
    _FakeDate._mock_today = mock_day
    monkeypatch.setattr(seasonal, "date", _FakeDate)


def test_get_easter_known_dates():
    assert seasonal._get_easter(2024) == date(2024, 3, 31)
    assert seasonal._get_easter(2025) == date(2025, 4, 20)
    assert seasonal._get_easter(2026) == date(2026, 4, 5)


def test_get_season_off_season_returns_empty(monkeypatch):
    _set_today(monkeypatch, date(2026, 7, 15))
    assert misc.get_season(return_icons=False) == ""
    assert misc.get_season(return_icons=True) == ""


def test_get_season_halloween_boundaries_and_icons(monkeypatch):
    halloween_icons = ["🎃", "👻", "🦇", "🕷️", "🧙"]
    _set_today(monkeypatch, date(2026, 10, 24))
    assert misc.get_season(return_icons=False) == ""
    for day in (date(2026, 10, 25), date(2026, 10, 31)):
        _set_today(monkeypatch, day)
        assert misc.get_season(return_icons=False) == "Halloween"
        icons = misc.get_season(return_icons=True)
        matched = [icon for icon in halloween_icons if icon in icons]
        assert len(matched) == 2
        assert "".join(matched) in (icons, icons[::-1]) or len(icons) == sum(
            len(i) for i in matched
        )


def test_get_season_christmas_boundaries_and_icons(monkeypatch):
    winter_icons = ["🎄", "❄️", "⛄", "🎁", "🦌"]
    for day in (date(2026, 11, 1), date(2026, 12, 25), date(2026, 12, 31)):
        _set_today(monkeypatch, day)
        assert misc.get_season(return_icons=False) == "Christmas"
        icons = misc.get_season(return_icons=True)
        matched = [icon for icon in winter_icons if icon in icons]
        assert len(matched) == 2
        assert len(icons) == sum(len(i) for i in matched)


def test_get_season_easter_window_and_icons(monkeypatch):
    easter_icons = {"🐣", "🐰", "🥚", "🌷", "🍫"}
    _set_today(monkeypatch, date(2026, 3, 29))
    assert misc.get_season(return_icons=False) == ""
    _set_today(monkeypatch, date(2026, 4, 7))
    assert misc.get_season(return_icons=False) == ""
    for day in (date(2026, 3, 30), date(2026, 4, 5), date(2026, 4, 6)):
        _set_today(monkeypatch, day)
        assert misc.get_season(return_icons=False) == "Easter"
        icons = misc.get_season(return_icons=True)
        assert len(icons) == 2
        assert all(ch in easter_icons for ch in icons)
