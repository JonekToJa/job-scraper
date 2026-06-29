import os
import stat

from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager


def _resolve_chromedriver_path() -> str:
    """
    Returns the path to a runnable ``chromedriver`` binary.

    webdriver-manager 4.x has a long-standing bug on Apple Silicon where
    ``ChromeDriverManager().install()`` returns a sibling file from the
    extracted archive (e.g. ``THIRD_PARTY_NOTICES.chromedriver``) and marks
    *that* file executable instead of the real binary. Trying to launch it
    raises ``[Errno 8] Exec format error`` because it is plain text, not a
    Mach-O executable. We defend against that here by locating the actual
    ``chromedriver`` next to whatever path wdm hands back and making sure it
    has the executable bit set.
    """
    path = ChromeDriverManager().install()

    if os.path.basename(path) != "chromedriver":
        candidate = os.path.join(os.path.dirname(path), "chromedriver")
        if os.path.isfile(candidate):
            path = candidate

    # wdm sometimes chmod's the wrong file, so guarantee ours is runnable.
    st = os.stat(path)
    os.chmod(path, st.st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    return path


def get_driver():
    """
    Retrieves a WebDriver instance for Chrome browser.

    Returns:
        webdriver.Chrome: WebDriver instance for Chrome browser.
    """
    return webdriver.Chrome(service=ChromeService(_resolve_chromedriver_path()))
