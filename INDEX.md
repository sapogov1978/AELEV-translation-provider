# Карта репозитория для агента

Документация каждого выпуска остаётся в этом репозитории. Для нормативных границ используйте [SPEC.md](SPEC.md), для установки, выпуска и отката — [USER_MANUAL.md](USER_MANUAL.md), для решений — [локальный реестр ADR](docs/adr/INDEX.md), выбирая тот же commit или тег, что и выпуск.

[Карточка провайдера в энциклопедии AELEV](https://github.com/sapogov1978/aelev/blob/main/docs/encyclopedia/translation-provider.md) даёт общую навигацию и версионированное зеркало. Его исходный commit и SHA-256 указаны в карточке и манифесте снимка; новые изменения здесь не включаются автоматически. Зеркало может быть старше выпуска, не заменяет его локальную документацию и не используется сборкой или работающим провайдером.

| Вопрос | Где искать |
|---|---|
| Что является продуктом | `README.md`, `SPEC.md` |
| Как собирать, выпускать и откатывать | `USER_MANUAL.md` |
| Граница с Translator | `contracts/opaque-translation-v1.json`, `contract.py`, `app.py` |
| API-исполнение и cache | `src/aelev_translation_provider/engine.py` |
| Модель и execution profile | `provider.lock.json` |
| Domain-preserving instructions | `prompts/domain-preserving-translation-v1.txt` |
| Readiness и запуск | `__main__.py`, `healthcheck.py`, `Dockerfile` |
| Ключевые решения | `docs/adr/INDEX.md` |
| Открытые admission gates | `TASKS.md` |
| История standalone-выбора | `PROVENANCE.md`, `docs/audit/model-selection/` |
| Автоматические проверки | `test/`, `.github/workflows/` |
