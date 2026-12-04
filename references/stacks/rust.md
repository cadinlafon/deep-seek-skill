# Rust Stack Guide

Memory safety removes whole bug classes, but logic, authorization, injection, and panics remain.

## Security

- **`unsafe` blocks**: each is a place where memory safety is the author's responsibility. Check invariants are documented and upheld (bounds, aliasing, lifetimes, `Send`/`Sync` impls).
- **SQL**: `sqlx::query(&format!(...))` — prefer `query!` macros or bound parameters; Diesel `sql_query` with interpolation; SeaORM raw statements.
- **Commands**: `Command::new("sh").arg("-c").arg(user)`.
- **Paths**: `Path::join` with an absolute user path replaces the base; `..` components.
- **Web frameworks**: Axum/Actix/Rocket — auth via extractors/middleware/guards; check every route uses the auth extractor or layer. Axum `Router::layer` applies only to routes added **before** the call; `route_layer` vs `layer` semantics.
- **Deserialization**: `serde` with `#[serde(deny_unknown_fields)]` absent on request types that map to privileged fields (mass assignment analog).
- **TLS**: `danger_accept_invalid_certs(true)` (reqwest).

## Bugs and reliability

- `unwrap()`/`expect()`/indexing (`v[i]`) on user-controlled data → panics → in a web server, a 500 or a crashed task; in `panic = "abort"` builds, process exit.
- Integer overflow panics in debug but **wraps in release** — use `checked_*`/`saturating_*` for money/quantities.
- `as` casts silently truncate (`u64 as u32`, `f64 as i64`).
- Async: blocking calls (`std::fs`, `std::thread::sleep`, sync DB drivers) inside async tasks; spawned tasks whose `JoinHandle` is dropped lose panics/errors; holding a `std::sync::Mutex` guard across `.await`.
- `reqwest::Client` has no default timeout.

## Dependencies

- `cargo audit` (RustSec); `cargo deny` configs if present. Check `Cargo.lock` committed for binaries.

## False positives

- `unwrap()` on values proven present (e.g. compile-time constants, regex literals).
- `unsafe` in well-audited dependencies — out of scope unless the project vendors/modifies them.
