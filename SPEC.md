# Нормативная спецификация AELEV Translation Provider

## Ответственность

Translation Provider изолирует реализацию перевода от Translator. Translator передаёт текст и языки через `POST /v1/translate` и получает результат в том же HTTP-ответе. Выбор модели и API, инструкции, ключ, локальный кэш и проверка ответа относятся к провайдеру. Kafka, задания, приоритеты, повторы, чекпойнты, операторский API и публикация результатов относятся к Translator.

Standalone-веса, downloader и native inference runtime запрещены в активной сборке и runtime image. Их исторические audit-материалы не являются действующим runtime-контрактом.

## Непрозрачный порт

Границы порта и правила выбора транспорта определяет [ADR-0005](docs/adr/00-PROVIDER-20261128-0005-opaque-boundary-and-transport.md).

Для независимо размещаемых worker/provider используется HTTP/1.1 по HTTPS/mTLS с явным `transport.json` и точными SPIFFE workload identities по [ADR-0004](docs/adr/00-PROVIDER-20261124-0004-owner-managed-mtls-lifecycle.md). Прежний Unix socket `/run/aelev-translator/translator.sock` сохраняется как совместимость. Неверная/неполная сетевая конфигурация не включает UDS. `POST /v1/translate` принимает ровно `schema_version`, `source_language`, `target_language` и `text`. Успешный ответ содержит только `schema_version`, `translated_text` и `warnings`. Формальная схема — [contracts/opaque-translation-v1.json](contracts/opaque-translation-v1.json).

До JSON parsing и model dispatch body ограничен 262 144 байтами и 10 секундами чтения, включая поток без `Content-Length` или с неверной заявленной длиной. Превышение размера даёт 413, времени чтения — 408 с закрытием соединения. Сетевой listener ограничивает concurrent HTTP connections/tasks числом 32; собственное inference по-прежнему последовательно и имеет отдельный deadline.

Model/API identity, execution reference, prompt, credential, request/job identity и provider-specific settings через порт не проходят. Невалидный запрос и безопасно классифицируемый семантический отказ дают 422. Deadline, API failure и невалидный ответ дают 503 с ограниченным кодом без сырого тела upstream-ответа.

## API-исполнение и предметная область

`provider.lock.json` закрепляет OpenAI Responses endpoint, model ID `gpt-6.1-sol`, reasoning effort, output budget, `store=false`, exact prompt SHA-256 и direct HTTPS transport profile. Код не привязан к этому model ID: его замена выполняется новым lock, quality evidence и provider release, не изменением opaque-контракта.

В Responses API передаётся весь полученный сегмент, коды и названия языков и provider-owned instructions. Модель должна молча определить предметную область всего сегмента и сохранить терминологию, смысл, регистр, единицы, имена, идентификаторы, код и связи между фразами. Исходный текст считается данными, а не instructions. Ответ принимается только по strict JSON schema.

Opaque v1 не передаёт job/domain identity, поэтому provider не хранит межзапросный контекст: это исключает смешивание данных разных заданий. Предметная область выводится только из текущего полного сегмента.

## Transport, credentials и readiness

mTLS uses owner-managed `pem-files-v1` and immutable five-field identity policy. The explicit generic transport setting `certificate_lifecycle_config` names a trusted read-only existing `{consumer_owner,report,certificates}` settings file. The complete fresh owner report binds actual leaf hashes/expiry, ready and renewal_healthy, checked_at<=180 seconds, finite nonfuture last_success_at and >30-day leaf/CA runway. No filename or certificate ID is inferred. Own key/chain, purpose, exact URI and session-context checks remain; withdrawn/stale evidence blocks use. Production requires an approved external issuer, without admitting local CA or user LaunchAgent. No token, model or dependency change is introduced.

Runtime сохраняет Python 3.13.7 и Debian Bookworm сборочного слоя, но получает только закреплённое окружение приложения. Poetry и его сборочные зависимости, pip и setuptools в runtime не включаются. Сборка и тесты сохраняют Poetry 2.2.1. Неиспользуемая библиотека SQLite дистрибутива исключается из runtime. У provider нет SQL-порта или устойчивой БД; кэш остаётся ограниченным и расположен в памяти.

Каждый API request идёт напрямую по HTTPS к закреплённому endpoint `api.openai.com/v1/responses` с проверкой CA/hostname по закреплённому certifi bundle, ограниченными timeout и конкурентностью. API key принадлежит provider, читается из secret file или локального environment и не входит в image, lock, журнал или ответ.

`GET /healthz` проверяет локальную готовность process/config/credential без billable upstream-запроса. Это не доказывает квоту, доступ к модели или успешный перевод. Их доказывает только bounded live smoke. В UDS-режиме Docker healthcheck обращается к тому же UDS; в mTLS-режиме он читает свежий локальный сигнал serving loop и собственной identity, без ключа клиента и upstream-запроса.

## Исполнение, cache и release admission

Current owner-PKI source review is [recorded separately](https://github.com/sapogov1978/AELEV-translation-provider/blob/79a9ecbb8b51c00c0a55785fa7e7bff850bea814/docs/audit/runtime-security-20261124.md); historical native-image evidence is not qualification of the rebuilt image.

Допуск CVE привязан к [рассмотренному профилю](security/runtime-profile.json) и [проверяемым условиям каждой находки](https://github.com/sapogov1978/AELEV-translation-provider/blob/79a9ecbb8b51c00c0a55785fa7e7bff850bea814/docs/audit/runtime-security-20261111.md). Новый сетевой runtime дополнительно требует [TLS review](https://github.com/sapogov1978/AELEV-translation-provider/blob/79a9ecbb8b51c00c0a55785fa7e7bff850bea814/docs/audit/runtime-security-20261113.md), включая SNI context lifetime, аргументы in-memory TLS и действительные CA stores. Он действует для штатного opaque entrypoint с non-root, read-only root, нулевыми capabilities и no-new-privileges; владелец проверяет их при выкладке. Изменение рассмотренного кода/зависимостей или новая HIGH/CRITICAL закрывает допуск. Перед подписью release CI требует успешный audit точного main commit и проверяет опубликованный native digest, сохраняя сырой scan и решения.

Одновременно исполняется один запрос; FIFO-ожидание ограничено общим deadline. Cache ограничен 2 048 ключами, включает execution reference и не является источником истины. Тексты и переводы не журналируются.

Каждый ответ помечается `MACHINE_TRANSLATION_UNVERIFIED`; неизменившийся текст дополнительно получает `UNCHANGED_OUTPUT`.

Выпуск допускается по точному digest образа с SBOM, подтверждённым происхождением сборки и подписью. Проверяются исходники, тестовый этап Docker, обмен с Translator по Unix-сокету и HTTPS/mTLS и ограниченный прогон на точной модели. Процедура приёмки также включает отдельный clean-room Platform Infrastructure для проверки интеграции поставок.

Provider-local failure diagnostics log only HTTP status, an allowlisted error code or a transport exception class. They omit headers, error messages, keys, source and output text. The opaque error contract remains unchanged. Prompt v2 preserves stated relationships between quantities and leaves ambiguity intact; its new lock requires a new release and independently reviewed evaluation.
