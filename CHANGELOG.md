# Changelog

- 2026-11-28 — из security-ветки перенесено исправление проверки CVE. Удалено ошибочное сопоставление `CVE-2026-76844` с `zlib1g`. Находки с уровнем HIGH или CRITICAL по этому идентификатору теперь блокируют проверку, а отдельное правило для `CVE-2026-85091` сохраняется. Обновлён SHA-256 проверяющего скрипта и добавлены регрессионные тесты. [Исходный отчёт](https://github.com/sapogov1978/AELEV-translation-provider/blob/cc7600d1191c202290706f2692fd9d45c9e01567/docs/audit/runtime-security-rule-correction-20261121.md)

- 2026-11-28 — добавлен pre-commit для локального Graphify и синхронизации хранилища RMS `AELEVTranslationProvider`.

- 2026-11-28 — README, схема и руководство объясняют, как Translation Provider изолирует реализацию перевода от Translator. Translator ведёт задания Kafka, публикует результаты и вызывает провайдер через `POST /v1/translate`. [История выпусков](docs/releases.md)

- 2026-11-28 — руководство описывает автономный запуск контейнера по Unix-сокету и HTTPS. Подключение к очередям и сборка инсталляции относятся к документации установщика и Translator.

- 2026-11-28 — опубликован и проверен подписанный v0.2.2 для AMD64 и ARM64. Три контрольных перевода через OpenAI по HTTPS/mTLS выполнены на точном ARM64-образе. [Результаты выпуска](docs/releases.md#v022)

- 2026-11-28 — руководство пользователя описывает первый запуск одного контейнера, перевод, подключение приложения и диагностику ошибок. Публикация образов описана в документации выпуска, а настройка сетевых сертификатов — в руководстве Platform Infrastructure.

- 2026-11-28 — `.env.example` содержит одну строку `OPENAI_API_KEY` для создания локального файла ключа. Руководство оператора описывает создание и автоматическое подключение файла, команды запуска и проверку состояния контейнера при локальном и отдельном сетевом размещении.

- 2026-11-28 — удалён дублирующий THIRD_PARTY_NOTICES.md и его копирование в образ. Состав зависимостей описывают poetry.lock и SBOM образа.

- 2026-11-28 — в TASKS.md отдельно указаны подтверждённые сборка и запуск провайдера, проверка сетевого подключения, подписанный worker и полный clean-room инфраструктуры. Пункт следующего выпуска относится к точному образу с PEM-сертификатами.

- 2026-11-28 — README приведён к общему формату AELEV. Ссылки на документы и история выпусков доступны в профильных файлах.

- 2026-11-28 — отчёты аудита перенесены в архив AELEV. Локальные проверки используют файлы этого репозитория. Сведения о проверенных выпусках собраны в [docs/releases.md](docs/releases.md).

- 2026-11-28 — ADR-0005 сводит действующие требования к непрозрачному порту, mTLS и выпуску Translation Provider. ADR-0001 и ADR-0003 полностью заменены и перенесены в архив с сохранением текста решений. Зафиксировано правило замены целого ADR или раздела с существующим заголовком. В PROVENANCE.md уточнено происхождение TLS-кода.

- 2026-11-28 — Markdown-документация приведена к правилу AELEV «один абзац на одну физическую строку».

- 2026-11-28 — для CI audit закреплён runner `ubuntu-24.04` с Python `3.13.7`.

- 2026-11-28: README и локальная карта INDEX.md связаны с карточкой Translation Provider в энциклопедии AELEV; AGENTS.md закрепляет сохранение ссылок и собственных документов выпуска. Зеркало версионировано исходным commit, не подменяет локальные документы и не является зависимостью сборки или работы. SPEC, руководства, ADR и контракты сохранены. Оценка до правки — 3–5 минут на навигацию и проверку ссылок.

- 2026-11-28: keep generated Graphify graphs, query memory and caches local under ignored `graphify-out/`; no runtime, model or contract change.

- 2026-11-24: mTLS перешёл на существующий owner-managed `pem-files-v1` и свежую полную ADR-0166 lifecycle-квитанцию. Явный generic `certificate_lifecycle_config` в transport.json сохраняет opaque-рецепт без env/command/entrypoint overrides. Точные URI, key/chain/EKU, горячая перечитка и запрет dispatch старой сессии сохраняются; model/prompt/dependency locks и opaque v1 неизменны. Новые TLS tests используют только ephemeral PKI; новый source/image требует отдельного security допуска.

- 2026-11-13: подписанный v0.2.1 прошёл обе native security-проверки, 77 arm64 tests и 20 новых переводов через mTLS с отдельным смысловым review. Полная опись сохраняет неуспешный startup до inference, rejected v0.2.0, raw findings и незакрытые signed-worker/identity/physical/platform gates; рабочие очереди не возобновлялись.

- 2026-11-13: выпущенный v0.2.0 не допущен по качеству: ручной review нашёл добавленную связь между числами в одном из 20 переводов. Отдельный 503 и единственный повтор сохранены. Кандидат v0.2.1 закрепляет prompt v2 с запретом добавлять subset/overlap/total и сохранять неоднозначность; модель и opaque API не меняются. Известная ошибка усилена в corpus gate, который не заменяет смысловую проверку. Provider-local diagnostics различают безопасные HTTP/code и transport class без ключей, headers, сообщений и текста; opaque ошибки сохранены.

- 2026-11-13: кандидат 0.2.0 прошёл native arm64: 71 provider test, 34 worker transport tests, раздельный network bundle и ограниченный security gate при сохранённых raw findings. Публичная опись фиксирует source/evidence hashes и открытые release/quality/physical-host gates; новые source/transport не объявляются допущенными по receipt v0.1.1. Руководство уточняет существующий keyless image-signing workflow: версия задаётся annotated tag, подпись относится к exact image digest.

- 2026-11-13: для кандидата 0.2.0 выполнен отдельный source review CPython TLS advisories без изменения Python/Bookworm. Native gate требует отсутствие известных root paths compromised CA в system/certifi bundles; image environment не допускает SSL trust/key logging overrides. TLS 1.3 HRR с GC/renewal проверяет callback context. Raw OS findings сохраняются; допуск ограничен exact source/image profile.

- 2026-11-13: каждый mTLS HTTP dispatch связан с фактическим SSLContext завершённого handshake. Смена CA/SVID прекращает допуск уже открытого соединения до нового handshake; это закрывает обход актуального доверия через keep-alive. Отрицательная проверка подтверждает отсутствие inference dispatch и работу нового разрешённого клиента без listener restart.

- 2026-11-13: входной opaque HTTP body ограничен 256 KiB и 10 секундами до JSON parsing/inference, без доверия к Content-Length; чрезмерный/медленный поток закрывается с 413/408. mTLS listener ограничивает concurrent HTTP requests числом 32; текстовый контракт и отдельный inference deadline сохраняются.

- 2026-11-13: после воспроизведённого отказа на первом пустом TLS mount runtime заранее создаёт `/run/secrets/compute-provider` для UID/GID `10001:10001` с mode `0700`. Это позволяет отдельной подготовке собственных ключей работать без chown capabilities; существующие SVID volumes и их содержимое не меняются.

- 2026-11-13: по подтверждённому ADR-0003 добавлен явный HTTPS/mTLS transport для независимых worker/provider с точной SPIFFE identity, обновлением SVID и отказом при withdrawal; opaque v1, model/prompt lock и UDS-совместимость сохранены. mTLS readiness использует свежий локальный сигнал serving loop без client key или API call. Новый runtime требует отдельного security/release/quality допуска и не наследует доказательства v0.1.1.

- 2026-11-11: точный подписанный v0.1.1 проверен на обеих native-архитектурах по закреплённому ограниченному security-профилю; 20 новых live-переводов отдельно проверены по смыслу. Пройдена изолированная UDS-проверка с exact Translator worker; сырой CVE scan сохранён, полный инфраструктурный clean-room и допуск площадки остаются отдельными gates.
- 2026-11-11: допуск CVE ограничен закреплёнными исходниками, зависимостями и защищённым режимом opaque provider. Сырой scan сохраняется; новая HIGH/CRITICAL или изменение рассмотренного кода закрывает допуск. Подпись выпуска требует успешного audit точного main commit и проверки опубликованного amd64 digest; доказательства сохраняются в артефакте workflow.
- 2026-11-10: добавлена автономная проверка точного image ID в обоих Python-окружениях: отсутствие сборочных инструментов, SQLite, MiniZip и systemd-homed. CI сохраняет проверяемый отчёт; проверка не требует сети/ключей и не заменяет полный допуск CVE.
- 2026-11-10: неиспользуемая SQLite дистрибутива исключена из runtime после проверки удаления единственного пакета без зависимых удалений. Кэш provider остаётся в памяти; хранилища и очереди Translator не затрагиваются.
- 2026-11-10: release workflow заново выполняет обновление пакетов ОС; сборка проверяет отсутствие сборочных инструментов в глобальном и прикладном Python-окружении.
- 2026-11-10: runtime отделён от слоя Poetry после обнаружения уязвимых сборочных инструментов в опубликованном образе. Python, Debian Bookworm и lock зависимостей приложения сохранены; глобальные и virtualenv-установщики исключены из runtime. Допуск уязвимостей ОС остаётся открытым.

## Unreleased

- Bound the tagged `v0.1.0` image to its own 20/20 UDS smoke, reviewed raw translations and tag-identity signature, SBOM and provenance receipts; retained the earlier image's quality report as separate historical evidence.
- Repaired the historical standalone quality report's alternates link to its immutable source commit after retirement of the active standalone artifact.
- Recorded the 2026-11-10 exact OpenAI image UDS quality evaluation: 20/20 contract/literal checks and explicit semantic review; platform clean-room admission remains separate.
- Quality smoke requires an immutable image reference, persists partial/failure evidence, and optionally records the repository corpus opaque exchanges for semantic review without provider credentials or upstream headers.
- Provider release publishes one signed multi-platform index for `linux/amd64` and `linux/arm64`, so the immutable digest is directly runnable on hosted Linux and Apple Silicon Docker without emulation.
- Removed the standalone model, weight downloader and native `llama.cpp` runtime from the active build and image.
- Added a lock-pinned OpenAI Responses API client using `gpt-6.1-sol` over direct HTTPS with system CA verification.
- Added a digest-pinned domain-preserving prompt, full-segment language context, `store=false`, strict structured output and bounded opaque failures.
- Added an ignored `.env.local` API-key placeholder; no credential is committed, printed, sent in the Docker build context or required by offline validation and image build.
- Kept opaque UDS v1 unchanged; the prepared Platform compute recipe leaves the local API key as the only missing runtime input before a bounded live check.
- Switched the provider release to an ephemeral GitHub-hosted Ubuntu 24.04 x86_64 runner, reclaiming unused preinstalled SDK space and disabling the oversized release cache; self-hosted infrastructure is now only an evidence-driven fallback.
- Published the first verified Linux amd64 provider image with SBOM, provenance, keyless signature and an immutable digest artifact.
- Added a bounded GitHub-hosted quality gate that exercises the exact release digest over the approved 20-case synthetic corpus through the opaque UDS and emits output hashes without user data.
- Quality drift diagnostics may print the expected and actual text only for the repository-owned synthetic corpus; arbitrary or user-provided text remains excluded from workflow evidence and logs.
- The quality gate completes the entire bounded corpus before reporting all synthetic baseline drifts, avoiding one rerun per diagnostic difference.
- Reviewed two release-specific, semantically equivalent synthetic outputs in a digest-bound allowlist; the historical baseline, literal checks and all other exact comparisons remain unchanged.
- The exact signed provider release passed all 20 approved synthetic quality cases on a fresh GitHub-hosted runner and emitted hash-only PASS evidence.

## 2026-11-06

- Provider выделен из исторического дерева `translator-service` в отдельный продукт с сохранением Git-истории provider-specific реализации.
- Kafka, PostgreSQL, operator API, очередь, publisher и consumer-specific код удалены из provider; граница сведена к opaque HTTP v1 поверх Unix socket.
- Веса Index Translate 9B, `llama.cpp`, prompt, cache, lock, downloader и healthcheck закреплены за provider image и не раскрываются Translator.
- Добавлены нормативная спецификация, операторский manual, ADR, contract schema, provenance и официальные ссылки производителей.
- Добавлены CI и подписываемый GHCR release с SBOM/provenance; production admission по mutable tag запрещён.
- Runtime image содержит официальные Apache-2.0 и llama.cpp MIT license texts; неподтверждённая CPU-архитектура явно не считается поддерживаемой.
