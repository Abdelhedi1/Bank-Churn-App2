"""Theme support: every page loads theme.js first, and the stylesheet defines both palettes."""
import re
from pathlib import Path

from .conftest import client_for

CSS = Path("app/static/css/app.css").read_text(encoding="utf-8")


def test_login_and_app_pages_load_theme_script_before_the_stylesheet(env):
    pages = [env.test_client().get("/login").get_data(as_text=True),
             client_for(env, "admin").get("/").get_data(as_text=True)]
    for html in pages:
        assert "js/theme.js" in html
        assert html.index("js/theme.js") < html.index("css/app.css")  # no flash of the wrong theme


def test_topbar_has_theme_button(env):
    html = client_for(env, "executive").get("/").get_data(as_text=True)
    assert 'id="theme-btn"' in html and "i-moon" in html and "i-sun" in html


def test_theme_script_is_served(env):
    res = env.test_client().get("/static/js/theme.js")
    assert res.status_code == 200 and b"bc-theme" in res.data


def test_light_palette_overrides_every_dark_variable():
    root = re.search(r":root \{(.*?)\n\}", CSS, re.S).group(1)
    light = re.search(r':root\[data-theme="light"\] \{(.*?)\n\}', CSS, re.S).group(1)
    names = lambda block: set(re.findall(r"(--[\w-]+):", block))  # noqa: E731
    missing = names(root) - names(light) - {"--radius"}
    assert not missing, f"light theme does not set {sorted(missing)}"


def test_components_use_variables_not_fixed_colours():
    body = CSS.split("* { box-sizing", 1)[1].split("/* ---------- light theme", 1)[0]
    fixed = [c for c in re.findall(r"#[0-9a-fA-F]{3,6}\b", body) if c.lower() not in ("#fff", "#ffffff", "#3a78ff", "#2159e6")]
    assert not fixed, f"hard-coded colours would not follow the theme: {fixed}"
