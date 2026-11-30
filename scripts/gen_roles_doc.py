"""Rewrite docs/roles-and-permissions.md from app/roles.py. Run from the project root:

    python scripts/gen_roles_doc.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import roles  # noqa: E402

HEAD = """# Roles and permissions

The system has four actors. What each may do is defined in one place, `app/roles.py`; routes ask for a permission (`require_perm("view_customers")`), never for a list of role names. The menu, the Settings page and this table all come from that same file, and a test fails if this table drifts from it.

## The actors

| Actor | Who they are | Data they see |
|---|---|---|
"""
TAIL = """
## How to change a role
1. Edit `ROLES` (or `PERMISSIONS`) in `app/roles.py`.
2. Regenerate this table: `python scripts/gen_roles_doc.py`.
3. Run `pytest`: `tests/test_roles.py` checks every page, the menu and this document against the table.
"""


def build() -> str:
    out = [HEAD]
    for key in roles.ROLE_ORDER:
        r = roles.ROLES[key]
        out.append(f"| {r.label} | {r.summary} | {r.scope} |\n")
    labels = " | ".join(roles.ROLES[k].label for k in roles.ROLE_ORDER)
    out.append(f"\n## Permission matrix\n\n| Permission | What it allows | {labels} |\n")
    out.append("|---|---|" + "---|" * len(roles.ROLE_ORDER) + "\n")
    for perm, text in roles.PERMISSIONS.items():
        cells = " | ".join("yes" if roles.can(k, perm) else "-" for k in roles.ROLE_ORDER)
        out.append(f"| `{perm}` | {text} | {cells} |\n")
    out.append(TAIL)
    return "".join(out)


if __name__ == "__main__":
    (ROOT / "docs" / "roles-and-permissions.md").write_text(build(), encoding="utf-8")
    print("docs/roles-and-permissions.md updated")
