# Go Stack Guide

## Security

- **SQL**: `fmt.Sprintf` into `db.Query`/`Exec`; use `?`/`$1` placeholders. GORM `Raw`/`Exec`/`Where(string)` with concatenation; `Order(userInput)`.
- **Templates**: `text/template` renders HTML without escaping — use `html/template`. `template.HTML(userInput)` bypasses escaping.
- **Commands**: `exec.Command("sh", "-c", userString)`; safe form passes args separately.
- **Paths**: `filepath.Join(base, user)` then no prefix check; `http.ServeFile` with user paths; zip/tar extraction (zip-slip). Go 1.24+ `os.Root` helps.
- **SSRF**: `http.Get(userURL)`.
- **Crypto**: `math/rand` for tokens (use `crypto/rand`); `==` on MACs (use `hmac.Equal` / `subtle.ConstantTimeCompare`).
- **TLS**: `InsecureSkipVerify: true`.
- **Middleware**: chi/gin/echo/gorilla route groups — confirm auth middleware attached to every group; routes registered on the root router bypass group middleware.
- **JWT**: `golang-jwt` — check the `keyFunc` validates `token.Method` (algorithm confusion).

## Bugs

- Ignored errors (`val, _ := ...`, unchecked `err`).
- Loop variable capture in goroutines/closures before Go 1.22 (check `go` directive in `go.mod`).
- Writes to nil maps panic; nil pointer dereference on optional struct fields.
- `defer` inside loops (resources held until function returns); `defer resp.Body.Close()` before checking `err`.
- Data races on shared maps/slices — check whether CI runs `go test -race`.
- `time.Time` comparisons with `==` (monotonic clock/location) — use `Equal`.
- GORM `Updates(struct)` skips zero values (`false`, `0`, `""`).

## Performance and reliability

- `http.Client{}` and `http.DefaultClient` have **no timeout**.
- `http.Server` without `ReadHeaderTimeout` (Slowloris).
- Goroutine leaks on unbuffered channels with no reader; missing `context` cancellation.
- `resp.Body` not closed/drained → connection leaks.
- `http.MaxBytesReader` absent on body-reading handlers.

## Dependencies

- `govulncheck ./...` reports only vulnerabilities in called code — weigh highly. `go.sum` committed.

## False positives

- `exec.Command(name, args...)` with separate args.
- `text/template` used for non-HTML output (emails as plain text, config files).
