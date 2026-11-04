from pathlib import Path
from zoneinfo import ZoneInfo

from yt_outlier.quota import expected_reset_time


def test_windows_tzdata_dependency_and_pacific_reset_are_available():
    pyproject = Path("pyproject.toml").read_text()
    assert (
        "tzdata>=2024.1" in pyproject
        and "platform_system" in pyproject
        and "Windows" in pyproject
    )
    assert ZoneInfo("America/Los_Angeles").key == "America/Los_Angeles"
    assert "-07:00" in expected_reset_time() or "-08:00" in expected_reset_time()
