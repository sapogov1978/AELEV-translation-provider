# Руководство оператора AELEV Translation Provider

## Текущее состояние

Provider переведён на OpenAI Responses API. Локальная реализация и тесты не
запускают container и не вызывают API. Compute recipe предоставляет provider
исходящий HTTPS-доступ. Действующий API key предоставляется отдельно для каждой
установки. Проверка от 2026-11-10 подтвердила доступ и 20-case bounded live smoke
точного опубликованного image; она не заменяет допуск новой установки. Для
исторического v0.1.1 выполнена отдельная
[проверка exact release](docs/audit/provider-release-v0.1.1-20261111.md) с новым
live-запуском, проверкой смысла, обеих native-архитектур и UDS-пары.

## Что должен подготовить оператор

1. Локально заменить `REPLACE_WITH_OPENAI_API_KEY` в игнорируемом
   `.env.local`. Не передавать key в чат и не коммитить файл.
2. Для runtime смонтировать этот же `.env.local` только для чтения как
   `/run/secrets/provider/credential.env`; provider принимает единственную
   строку `OPENAI_API_KEY=...` и не раскрывает её Translator.

Корневая инфраструктура не владеет API key, model ID, prompt или
предметными данными. Она предоставляет только generic provider secret mount и
исходящее сетевое подключение.

## Независимый сетевой запуск

Worker и provider получают раздельные локальные TLS-каталоги и собственные ключи.
Provider читает `/run/secrets/compute-provider/transport.json`:

```json
{"schema_version":1,"transport":"mtls","listen_host":"0.0.0.0","listen_port":18487,"certificate_lifecycle_config":"/run/secrets/compute-provider/declared-lifecycle-settings.json"}
```

В том же read-only каталоге `identity.json` содержит ровно `schema_version=1`,
`environment` (`local`, `test`, `production`), `delivery` и точные
`server_spiffe_id`/`client_spiffe_id` под `/translator-service/` одного trust domain.
Например, роли `/translator-service/provider/primary` и
`/translator-service/worker/screening` задаются оператором явно, без discovery.
Это workload identities; replicas получают разные leaf certificates и ключи.

Во всех средах `delivery=pem-files-v1`: собственные `server.crt`,
`server.key` mode0600 и `client-ca.crt` поставляет существующий автоматический
PKI-оператор владельца. Минимальный каталог подключается read-only; ключ CA,
ключи других ролей и состояние issuer сюда не попадают.

`transport.json` задаёт абсолютный `certificate_lifecycle_config`. Это путь к
явно объявленному read-only JSON ровно `{consumer_owner,report,certificates}`:
report — абсолютный путь публичного отчёта, certificates — полное отображение
владельческих IDs в абсолютные public leaf-пути, включая свой server.crt.
Общего имени файла или ID нет. Отдельный standalone receiver может получить тот
же путь через `AELEV_TRANSLATION_PROVIDER_CERTIFICATE_LIFECYCLE_CONFIG`; opaque
Compose-рецепту не нужны env/command/entrypoint overrides.

Действующий schema1 report `telemetry-certificate-renewal` должен соответствовать
consumer_owner, полному healthy набору IDs, фактическим SHA/expiry leaf,
ready/renewal_healthy, checked_at<=180 секунд и конечному last_success_at не из
будущего. Запас leaf/CA обычного профиля более30 дней. Настройки неизменяемы;
обновляемый отчёт публикуется владельцем последним после атомарной доставки leaf.
Отсутствие, отзыв, подмена или устаревание закрывают readiness и dispatch.
Production требует утверждённый внешний issuer; локальные CA/LaunchAgent этим
receiver не допускаются. Каждый peer сохраняет собственный ключ и точную URI.
Для разных хостов общий socket, ключи или volumes не требуются.
Конфигурация не содержит API key, model ID или prompt; provider credential
остаётся отдельным прежним mount. HTTP fallback запрещён.

Без transport/identity configuration прежний UDS-запуск совместим.
Присутствующая неверная конфигурация или identity без transport.json
завершает запуск с `PROVIDER_TRANSPORT_CONFIG_INVALID`.

## Проверка без key

Требуются Python 3.13, Poetry 2.2.1 и Docker с BuildKit:

```sh
poetry install
poetry run ruff check .
poetry run ruff format --check .
poetry run pyright
poetry run pytest -q
docker build --target test .
docker build --target runtime .
```

`verify-config` проверяет lock и prompt digest во время build, но не
читает credential и не делает сетевой запрос. Build не запускает container.

## Bounded live smoke

Live smoke разрешён только после локального добавления key и проверки project
model access и quota. Для проверки используется точный image digest и
ограниченный синтетический corpus. Evidence содержит
только case ID, хеши, warnings и длительности.

`tools/release_quality_smoke.py` принимает только immutable `--image` вида
`ghcr.io/...@sha256:...` и сохраняет прогресс, включая отказ. Необязательный
`--raw-output <path>` записывает полные opaque UDS requests/responses только
фиксированного repository-owned corpus для отдельной проверки смысла.
Результат `PASS` закрывает автоматические проверки; поле
`semantic_review=REQUIRED_SEPARATELY` требует отдельного сопоставления переводов
с ожидаемым смыслом. Идентичность реально запущенного image проверяется
оператором по Docker inspect, подписи и provenance до запуска инструмента.

Healthcheck не заменяет live smoke: он подтверждает только локальную
готовность без billable API call.

## Выпуск и смена модели

1. Измените code, prompt или `provider.lock.json`; для prompt обновите
   SHA-256 и execution reference.
2. Добавьте запись в `CHANGELOG.md` и выполните все проверки.
3. Смена model ID не делается runtime environment override: нужны новый
   lock, representative evals, image digest и admission.
4. Создайте аннотированный version tag `vX.Y.Z`; workflow подписывает точный
   GHCR image digest, сохраняя SBOM, provenance и keyless signature. Подпись
   проверяется у image digest; version tag не является его заменой.
5. В подготовленном Platform clean-room запустите
   `tools/release_quality_smoke.py` против UDS exact digest. Repository workflow
   не создаёт и не хранит API key.
6. Пройдите clean-room gate с exact Translator worker digest.

## Диагностика и откат

- `PROVIDER_CREDENTIAL_UNREADABLE` — key отсутствует, остался placeholder или
  secret file не читается.
- `PROVIDER_RUNTIME_UNAVAILABLE` через opaque-порт — сеть, quota, API access
  или upstream не доступны; сырой upstream-ответ не раскрывается.
- `PROVIDER_RUNTIME_RESPONSE_INVALID` — ответ не совпал с exact model/status/
  structured-output profile.
- `PROVIDER_DEADLINE_EXCEEDED` — bounded timeout; Translator сохраняет job
  для своей retry policy.

Откат — замена только provider digest на ранее допущенный совместимый
digest. Не удаляйте UDS volume, Translator DB, Kafka topics или результаты.
Откат не восстанавливает отозванный credential, не означает `RESUME` и не
запускает остановленный worker.

## Provider-local failure diagnostics

`provider_upstream_failed` records HTTP status and a bounded allowlisted code,
including `insufficient_quota` versus `rate_limit_exceeded`, or the transport
exception class. It never records key values, headers, arbitrary upstream
messages or source/output text. These are private provider logs; the opaque
port keeps its existing generic technical codes. The initial v0.2.0 503 cannot
be retrospectively classified from its generic response.

Точный [v0.2.1](docs/audit/provider-release-v0.2.1-20261113.md) проверен отдельно:
20 mTLS переводов прошли ручной смысловой review, 77 native arm64 tests и оба
security-профиля. Signed network worker integration и допуск площадки остаются
отдельными gates; release.json или runtime health не допускают установку сами.
