# Roles and permissions

The system has four actors. What each may do is defined in one place, `app/roles.py`; routes ask for a permission (`require_perm("view_customers")`), never for a list of role names. The menu, the Settings page and this table all come from that same file, and a test fails if this table drifts from it.

## The actors

| Actor | Who they are | Data they see |
|---|---|---|
| Executive | Follows the churn KPIs. Read-only, no individual customer data. | Aggregated figures only. |
| Relationship manager | Looks after customers and acts on churn alerts. | Only the customers of their own branch. |
| Retention manager | Leads retention campaigns and reports on them. | All branches. |
| Administrator | Runs the platform: data, models, scoring, users and settings. | All branches. |

## Permission matrix

| Permission | What it allows | Executive | Relationship manager | Retention manager | Administrator |
|---|---|---|---|---|---|
| `view_dashboard` | See the portfolio dashboard and model status | yes | yes | yes | yes |
| `predict_single` | Score one customer by typing values into the form | yes | yes | yes | yes |
| `view_analytics` | See churn analytics charts and model quality | yes | yes | yes | yes |
| `manage_own_settings` | Change your own theme and password | yes | yes | yes | yes |
| `view_customers` | Browse customers and open a customer's risk factors | - | yes | yes | yes |
| `batch_predict` | Score a CSV file of customers and download the result | - | yes | yes | yes |
| `manage_retention` | See alerts and log retention actions (nothing is sent to customers) | - | yes | yes | yes |
| `export_high_risk` | Download the high-risk customer list | - | - | yes | yes |
| `view_reports` | Read the monthly KPI report | yes | - | yes | yes |
| `manage_data` | Upload data, choose features and train models | - | - | - | yes |
| `run_scoring` | Run the portfolio scoring job | - | - | - | yes |
| `configure_system` | Change the alert threshold | - | - | - | yes |
| `manage_users` | Create users and switch accounts on or off | - | - | - | yes |
| `view_audit` | Read the audit log | - | - | - | yes |

## How to change a role
1. Edit `ROLES` (or `PERMISSIONS`) in `app/roles.py`.
2. Regenerate this table: `python scripts/gen_roles_doc.py`.
3. Run `pytest`: `tests/test_roles.py` checks every page, the menu and this document against the table.
