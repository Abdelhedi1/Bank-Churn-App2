# Changelog

All notable changes. Newest at the top. Based on [Keep a Changelog](https://keepachangelog.com).

## [Unreleased]

### Added
- Clear separation of the four actors: `app/roles.py` is the single table of who can do what (13 permissions); routes use `require_perm`, the menu and the dashboard role banner follow it. `docs/roles-and-permissions.md` and `tests/test_roles.py` keep docs and code aligned.
- Initial project scaffold from the CS 488 starter template.
- Flask web app: Home, Data, Features, Training and Prediction pages with a JSON API.
- ML core (`app/ml.py`): cleaning, feature engineering, Logistic Regression + LightGBM with SMOTE and 5-fold CV, KS/AUC metrics.
- Single-customer and batch (CSV) scoring with downloadable results.
- pytest tests (synthetic data) and ADR 0002 (Flask instead of Streamlit).
- Light and dark theme: all colours are CSS variables, a top-bar button switches theme, the choice is remembered in the browser and charts restyle live (`static/js/theme.js`).
- Settings page (menu entry and user menu): profile, light/dark/system theme choice, change own password (current password required, audited) and the role/permission table. New permission `manage_own_settings`; `scripts/gen_roles_doc.py` regenerates `docs/roles-and-permissions.md`.
- Data source tracking and reset: the file the customers came from is recorded and shown on the dashboard and the Data page, the dashboard has a clear empty state, and an administrator can delete all customer data (typed confirmation, audited) to start over with a different file.
- Fixed: SMOTE now runs inside each cross-validation training fold (imblearn pipeline) instead of before the split, so the cross-validation AUC no longer contains synthetic copies in the validation folds. `tests/test_cv_leakage.py` proves SMOTE never sees a validation fold.
- Loading a CSV or the sample file now scores the customers right away (in the background) when a model is active, so the dashboard is not stale until the weekly job.

### Added (data)
- `data/Bank Customer Churn Prediction.csv`: 8,000-customer stratified sample (seed 42) of the public Churn_Modelling dataset; surnames and row numbers removed, columns renamed to the app's schema. The Data page's "Load sample data" button uses it.

### Changed
- `age`, `gender`, `tenure` and `balance` are now optional. Only credit_score, country, products_number, credit_card, active_member, estimated_salary and the churn target are required; features needing a missing column are skipped and the prediction form shows only the columns the model uses.

### Fixed
- Bugs carried over from the Streamlit prototype: missing imports, undefined `y` in model evaluation, swapped `roc_auc_score` arguments, a variable shadowing the `train_lr` function, and a gauge chart that was rendered twice.

## Unreleased — Lab 6 full web app
- Dark "BankChurn AI" interface (dashboard, prediction, insights, analytics, retention, data, admin).
- Login, roles, audit log, masked ids, alerts, weekly scoring, monthly report.
- Model management with LR vs LightGBM comparison; 8,000-customer demo dataset.
- Added skills (`.claude/skills`, `.github/skills`, `.cursor/skills`) and MCP configs.
