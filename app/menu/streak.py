"""Чистая логика стрика — без Mongo и без FastAPI, чтобы её можно было
проверить юнит-тестами без поднятия базы (см. tests/test_streak.py).
"""

from datetime import date, timedelta
from typing import Optional


def compute_streak(
    last_activity_date: Optional[str],
    current_streak: int,
    longest_streak: int,
    cook_date: date,
) -> tuple[int, int]:
    """(новый current_streak, новый longest_streak) после готовки в день cook_date.

    - Готовка в тот же день, что и в прошлый раз: стрик не трогаем — иначе можно было
      бы накрутить его, просто отмечая несколько рецептов подряд за один день.
    - Готовка на следующий день после последней активности: стрик +1.
    - Любой другой случай (первая готовка вообще, разрыв на 2+ дня, испорченная
      дата в базе): серия считается начавшейся заново, с 1.
    """
    last = _parse_date(last_activity_date)

    if last == cook_date:
        new_current = current_streak or 1
    elif last == cook_date - timedelta(days=1):
        new_current = current_streak + 1
    else:
        new_current = 1

    return new_current, max(longest_streak, new_current)


def _parse_date(value: Optional[str]) -> Optional[date]:
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None
