# Java and Spring Stack Guide

## Security

- **SecurityFilterChain**: rule order matters — first match wins. `requestMatchers("/**").permitAll()` before specific rules opens everything. Check `anyRequest()` is last and is `authenticated()` or `denyAll()`.
- **Method security**: `@PreAuthorize` requires `@EnableMethodSecurity`; annotations on private methods or self-invoked methods are not applied (proxy-based AOP).
- **IDOR**: `repository.findById(id)` in controllers without ownership checks.
- **Mass assignment**: binding request bodies directly to JPA entities (`@RequestBody User user` then `save(user)`). Use DTOs.
- **Injection**: JPQL/HQL/native queries built with string concatenation (`createQuery("... where name = '" + name + "'")`); use parameters. SpEL evaluation of user input (`SpelExpressionParser().parseExpression(user)`). JNDI/LDAP lookups of user input.
- **Deserialization**: Java native serialization (`ObjectInputStream`) of untrusted data; Jackson default typing (`enableDefaultTyping`, `@JsonTypeInfo(use = Id.CLASS)`).
- **XXE**: XML parsers without disabling external entities (`DocumentBuilderFactory`, `SAXParserFactory`, `XMLInputFactory`).
- **Actuator**: `management.endpoints.web.exposure.include=*` exposes `/env`, `/heapdump`; check actuator security.
- **CSRF**: disabled (`csrf().disable()` / `csrf(c -> c.disable())`) on cookie-session apps.
- **Errors**: `server.error.include-stacktrace=always`, `include-message`.

## Bugs and data

- `@Transactional` on private methods or called from the same class is ignored; checked exceptions don't roll back by default.
- Lazy loading outside a session (`LazyInitializationException`) or Open Session In View hiding N+1 queries.
- `==` on `String`/`Integer` boxed values; `BigDecimal.equals` considers scale (`2.0` ≠ `2.00`), use `compareTo`.
- `Optional.get()` without presence check; `null` returns from repositories.
- Thread safety of singleton beans holding mutable state.

## Performance and reliability

- `RestTemplate`/`WebClient`/`HttpClient` without timeouts (`RestTemplate` default is infinite).
- Blocking calls in reactive (WebFlux) pipelines.
- Connection pool (HikariCP) sizing vs instance count.

## Dependencies

- No built-in audit for Maven/Gradle. Use OWASP Dependency-Check, Dependabot, or Snyk only if already configured. Check for Log4j 2 < 2.17.1, Spring4Shell-affected versions (Spring Framework < 5.3.18 / 5.2.20 on JDK 9+ with WAR deployment), Jackson-databind gadget-prone versions.

## False positives

- `csrf().disable()` on purely stateless token-authenticated APIs.
- Native queries with `:param` placeholders.
