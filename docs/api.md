# Routes

This app is server-rendered; it doesn't expose a JSON API. The complete list of
HTTP routes is below — useful when wiring scripts, monitoring, or a reverse
proxy.

| Method | Path                            | Purpose                                                  |
| ------ | ------------------------------- | -------------------------------------------------------- |
| GET    | `/`                             | Landing page with quick actions + rating summary         |
| GET    | `/sales/`                       | "Buy a part" form                                        |
| POST   | `/sales/`                       | Create a `Sale`, redirect to its rating page             |
| GET    | `/sales/<id>/rate`              | Rating form for a specific sale                          |
| POST   | `/sales/<id>/rate`              | Create the `Rating` linked to the sale                   |
| GET    | `/service/`                     | "Request a service" form                                 |
| POST   | `/service/`                     | Create a `ServiceRequest`                                |
| GET    | `/service/<id>/rate`            | Rating form for a service request                        |
| POST   | `/service/<id>/rate`            | Create the `Rating` linked to the service request        |
| GET    | `/complaints/`                  | Complaint form                                           |
| POST   | `/complaints/`                  | Create a `Complaint`                                     |
| GET    | `/ratings/`                     | Public ratings page (full HTML)                          |
| GET    | `/ratings/` + `HX-Request: true`| Just the list partial (`_list.html`) for HTMX swaps      |
| GET    | `/admin/`                       | Admin dashboard (HTTP Basic auth)                        |

## Authentication

- All form POSTs require a CSRF token (Flask-WTF). The `{{ form.hidden_tag() }}`
  call in each template emits the hidden input.
- `/admin/` uses HTTP Basic auth against `ADMIN_USERNAME` / `ADMIN_PASSWORD`.

## Status codes

- `200` — page rendered (including re-rendered form with inline errors).
- `302` — successful form submission → redirect (Post/Redirect/Get).
- `401` — `/admin/` without/with bad credentials.
- `404` — branded "Page not found" template.
- `500` — branded "Something went wrong" template.

## HTMX behavior

The ratings page uses `hx-get="/ratings/"` with `hx-trigger="every 30s"`. The
route detects HTMX via the `HX-Request` request header and returns only the
list partial — saving bandwidth and avoiding a full re-render.

If you want to add a JSON API in the future, the services layer is already
DTO-shaped, so a `routes/api.py` blueprint that calls `services.*` and
returns `jsonify(...)` would be a thin addition. See
[`architecture.md`](architecture.md).
