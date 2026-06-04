# Architecture

The application has three layers, with a hard rule: **only the services layer
touches the ORM**. Web routes and the CLIs talk to `services.py`, which talks
to `models.py` via SQLAlchemy. This makes input validation and SQL safety
single-source-of-truth concerns.

```
                 ┌────────────────────────────┐
                 │       Flask routes         │
                 │  (src/css_system/web)      │
                 └────────────┬───────────────┘
                              │
   ┌──────────────────────────┴──────────────────────────┐
   │                                                     │
   │  Interactive CLI         Faithful legacy CLI        │
   │  (cli/interactive.py)    (cli/legacy.py)            │
   │                                                     │
   └──────────────────────────┬──────────────────────────┘
                              │
                              ▼
         ┌─────────────────────────────────────┐
         │       services.py  (the only        │
         │       layer that touches the ORM)   │
         └───────────────┬─────────────────────┘
                         │
              ┌──────────┴──────────┐
              ▼                     ▼
         schemas.py            models.py
         (Pydantic DTOs        (SQLAlchemy
          for validation)       ORM models)
                                    │
                                    ▼
                            db.py + DATABASE_URL
                          (SQLite / MySQL / etc.)
```

## Why this shape?

- The original project had its database access scattered across six
  table-creation scripts and one giant procedural `if/elif` block. Adding the
  web UI without consolidating would have meant the same bug-prone SQL written
  twice.
- A skinny services module gives both the Flask blueprints and the CLIs one
  honest API — easy to mock in tests, easy to extend.
- Pydantic DTOs at the boundary mean a malformed phone number cannot reach the
  database; we fail fast with a 400 (web) or a printable error (CLI).

## Migration from the original schema

| Original table | Original columns | New model | New shape |
| -------------- | ---------------- | --------- | --------- |
| `1_comp_sales` | `cust_name, phno (BIGINT), email, address, part` | `Sale` | `id, customer_name, phone (VARCHAR), email, address, part, created_at` |
| `1_comp_service` | same shape | `ServiceRequest` | same as above + `service` |
| `rating_comment` | `phno, email, address, rating, comment` | `Rating` | `id, rating, comment, customer_name, phone, email, sale_id?, service_request_id?, created_at` |
| `sales_prob` | `cus_name, phno1, sa_name, prob` | `Complaint(kind="sales")` | merged |
| `servive_prob` *(typo)* | same shape | `Complaint(kind="service")` | merged + typo fixed |
| `sb_prob` | same shape | `Complaint(kind="delivery")` | merged |

### Why merge the complaint tables?

All three had identical column shapes; the only thing distinguishing them was
the table name. A `kind` discriminator gives the same expressivity with one
table, one index, one filter — and admin views can show all complaints sorted
by date without three `UNION ALL`s.

## Request lifecycle (web)

1. Browser → Flask blueprint (e.g. `sales.buy`).
2. Form submitted → `flask_wtf` validates CSRF + WTForms validators.
3. Route builds a Pydantic DTO (`SaleCreate(...)`) — a second validation pass.
4. Route calls `services.create_sale(session, data)` inside `session_scope`.
5. Service writes via the ORM. SQLAlchemy parameterizes the statement.
6. On success, `session_scope` commits; on exception, it rolls back.
7. Route flashes a message and redirects (Post/Redirect/Get).

## Why HTMX instead of a SPA?

- One template language. One mental model.
- Loading states and partial updates without a build step.
- The public ratings page (`/ratings/`) polls every 30 s via
  `hx-get` + `HX-Request` header; the server returns just the `_list.html`
  partial in that case.

## Why dual CLIs?

- `css-legacy-cli` reproduces the original Class XII flow verbatim — useful as
  a reference and for grading reproduction.
- `css-cli` shows what the same task looks like with a loop, validation, and
  shared business logic. Same database; both can be run interchangeably.
