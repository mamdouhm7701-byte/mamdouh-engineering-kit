# Django adapter

<!-- kit:mamdouh-engineering-kit -->

## Bootstrap and lifecycle

- Inspect `manage.py`, `wsgi.py`/`asgi.py`, `settings`, installed apps, `AppConfig.ready`.
- Trace URL configuration include order and signal registration.

## Middleware / pipeline

- Catalog `MIDDLEWARE` list order, auth backends, permission classes, signals; answer `reference.md` §12.
- Note process_request/view/response/exception hooks and short-circuits.

## Runtime tracing

- Trace: request → middleware → URL resolver → view/viewset → serializers/forms → ORM → response.
- Include Celery/tasks, management commands, and Channels consumers when present.
