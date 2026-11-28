# Карта репозитория для агента

Документация каждого выпуска остаётся в этом репозитории. Для нормативных границ используйте [SPEC.md](SPEC.md), для установки, выпуска и отката — [USER_MANUAL.md](USER_MANUAL.md), для решений — [локальный реестр ADR](docs/adr/INDEX.md), выбирая тот же commit или тег, что и выпуск.

[Карточка провайдера в энциклопедии AELEV](https://github.com/sapogov1978/aelev/blob/main/docs/encyclopedia/translation-provider.md) даёт общую навигацию и версионированное зеркало. Его исходный commit и SHA-256 указаны в карточке и манифесте снимка; новые изменения здесь не включаются автоматически. Зеркало может быть старше выпуска, не заменяет его локальную документацию и не используется сборкой или работающим провайдером.

| Вопрос | Где искать |
|---|---|
| Что является продуктом | `README.md`, `SPEC.md` |
| Как собрать и подключить провайдер | `USER_MANUAL.md` |
| Как выпустить новую версию | `docs/releases.md` |
| Контракт `POST /v1/translate` | `contracts/opaque-translation-v1.json`, `src/aelev_translation_provider/contract.py`, `src/aelev_translation_provider/app.py` |
| API-исполнение и cache | `src/aelev_translation_provider/engine.py` |
| Модель и execution profile | `provider.lock.json` |
| Domain-preserving instructions | `prompts/domain-preserving-translation-v1.txt` |
| Readiness и запуск | `__main__.py`, `healthcheck.py`, `Dockerfile` |
| Ключевые решения | `docs/adr/INDEX.md` |
| Открытые admission gates | `TASKS.md` |
| История standalone-выбора | `PROVENANCE.md`, [архив эксперимента AELEV](https://github.com/sapogov1978/aelev/blob/main/docs/reports/audit/INDEX.md#translation-provider) |
| Автоматические проверки | `test/`, `.github/workflows/` |

[Выпуски и результаты проверок](docs/releases.md).

## Локальный pre-commit

Установите `graphify` и `rms-memory` и откройте терминал в корне `AELEVTranslationProvider`. Для нового хранилища провайдера один раз выполните `rms-memory init`. Ключ зарегистрированного проекта — `AELEVTranslationProvider`. Затем установите хук.

```sh
sh tools/install_git_hooks.sh
```

При коммите хук обновляет локальный граф Graphify и синхронизирует выбранные заметки RMS. Файлы графа находятся в игнорируемом `graphify-out/`. Правки Markdown и Mermaid помечаются для смыслового обновления командой `/graphify --update`. Запись новых решений в RMS выполняется через `rms_write`.
