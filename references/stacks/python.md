# Python Stack Guide

Covers Python generally, Django (incl. DRF), Flask, and FastAPI.

## General Python

- **Injection**: `subprocess` with `shell=True` and interpolated strings; `os.system`; `eval`/`exec`; `pickle.loads`/`yaml.load` (without `SafeLoader`)/`marshal` on untrusted data; `jinja2.Template(user_input)` (SSTI).
- **Paths**: `os.path.join(base, user)` — an absolute `user` path discards `base`; check `resolve()` + prefix check. `tarfile.extractall` without filters (path traversal; Python 3.12+ supports `filter='data'`).
- **Crypto/randomness**: `random` for tokens (use `secrets`); `hashlib.md5/sha1` for passwords (use a password hasher).
- **Requests**: `requests.get(url)` has **no default timeout**; `verify=False`.
- **Bugs**: mutable default arguments; naive `datetime.now()` vs aware; `except Exception: pass`; late-binding closures in loops; `is` vs `==` for values.

## Django

- **Auth**: views missing `@login_required` / `LoginRequiredMixin` / DRF `permission_classes`; `DEFAULT_PERMISSION_CLASSES` set to `AllowAny`. Object-level permissions: `get_queryset` must filter by owner; `get_object_or_404(Model, pk=pk)` without owner filter is an IDOR.
- **DRF serializers**: `fields = '__all__'` exposes and accepts every field; `read_only_fields` missing for `owner`, `is_staff`, etc.
- **CSRF**: `@csrf_exempt` on cookie-authenticated views; DRF `SessionAuthentication` enforces CSRF, `TokenAuthentication` doesn't need it.
- **XSS**: `mark_safe`, `|safe`, `{% autoescape off %}`, `format_html` misuse.
- **SQL**: `.raw()`, `.extra()`, `RawSQL`, `cursor.execute(f"...")`.
- **Settings**: `DEBUG`, `SECRET_KEY` source, `ALLOWED_HOSTS`, `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, `SECURE_PROXY_SSL_HEADER` correctness.
- **Data**: `transaction.atomic`, `select_for_update` for read-modify-write; `F()` expressions for counters; `bulk_create` skipping `save()` signals/validation.
- **Performance**: N+1 in serializers/templates → `select_related`/`prefetch_related`.

## Flask

- No built-in CSRF (Flask-WTF `CSRFProtect`), no auth — check every route's decorator.
- `app.secret_key` hardcoded or default; `debug=True` (Werkzeug debugger = remote code execution if exposed).
- `render_template_string` with user input → SSTI. `Markup(user)` disables escaping.
- `send_file(user_path)` → use `send_from_directory`.
- Blueprints: `before_request` hooks only apply to their blueprint.

## FastAPI

- Auth via dependencies (`Depends(get_current_user)`): check each router/route; router-level `dependencies=[...]` vs per-route.
- Pydantic models: ensure response models (`response_model`) exclude sensitive fields (password hashes); request models should not include server-controlled fields.
- `async def` endpoints calling blocking I/O (sync DB drivers, `requests`) block the event loop — use `def` (threadpool) or async clients.
- CORS middleware `allow_origins=["*"]` with `allow_credentials=True` (Starlette rejects literal `*` with credentials for the header value, but regex/reflection configs can still be dangerous).
- Background tasks run after response in the same process — lost on crash.

## Dependencies

- `pip-audit -r requirements.txt` or against the environment; Poetry/uv lockfiles. Unpinned `requirements.txt` in Dockerfiles.

## False positives

- `subprocess.run([...])` with list args and `shell=False`.
- `yaml.safe_load`.
- `|safe` on content produced by a trusted sanitizer (e.g. `bleach.clean`, verify config).
