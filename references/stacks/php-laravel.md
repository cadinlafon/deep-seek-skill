# PHP and Laravel Stack Guide

## General PHP

- **Injection**: string-built SQL with `mysqli_query`/`PDO::query` (use prepared statements with bound params); `exec`/`system`/`shell_exec`/`passthru`/backticks; `eval`; `preg_replace` with `/e` (removed in PHP 7, but check legacy code); `include`/`require` with user input (LFI/RFI).
- **Deserialization**: `unserialize()` on user data → object injection / gadget chains. Prefer `json_decode`.
- **Type juggling**: `==` comparisons of hashes/tokens (`"0e123" == "0e456"` is true); use `hash_equals` and `===`.
- **XSS**: `echo $userInput` without `htmlspecialchars($x, ENT_QUOTES, 'UTF-8')`.
- **Files**: upload handling trusting `$_FILES['type']`; files stored under web root and executable as PHP.
- **Sessions**: `session_regenerate_id()` after login; cookie flags in `php.ini` or `session_set_cookie_params`.
- **EOL runtime**: check `composer.json` `require.php` and Docker base images.

## Laravel

- **Mass assignment**: `$guarded = []` or broad `$fillable` with `Model::create($request->all())`. Prefer `$request->validated()`.
- **Authorization**: Policies/Gates (`$this->authorize`, `can` middleware); route model binding does **not** imply ownership — check scoping (`->where('user_id', auth()->id())` or policies). Routes outside `auth` middleware groups.
- **Validation**: `FormRequest` `authorize()` returning `true` unconditionally (common scaffold default) — fine only if authorization happens elsewhere.
- **Blade**: `{{ }}` escapes; `{!! !!}` does not.
- **SQL**: `DB::raw`, `whereRaw`, `selectRaw`, `orderByRaw` with interpolated input; `orderBy($request->sort)` column injection.
- **Config**: `APP_DEBUG=true` in production (Ignition error pages leak env/code); `APP_KEY` committed; `env()` called outside config files returns null when config is cached.
- **CSRF**: `VerifyCsrfToken` `$except` list (or `validateCsrfTokens(except:)` in Laravel 11+) — webhook routes belong there, but must then verify signatures.
- **Queues**: jobs not idempotent with `tries > 1`; `failed_jobs` monitoring.
- **Data**: `DB::transaction`, `lockForUpdate`; soft deletes (`SoftDeletes`) and `withTrashed` misuse.
- **Dependencies**: `composer audit`.

## False positives

- `{!! !!}` rendering output of a trusted HTML purifier (verify).
- `DB::raw` with constant expressions.
