# Выпуски и результаты проверок

Общий порядок и история проверок собраны в [архиве AELEV](https://github.com/sapogov1978/aelev/blob/main/docs/reports/audit/INDEX.md#translation-provider).

## Проверенный образ

| Выпуск | Исходный коммит | Digest образа | Результаты |
|---|---|---|---|
| v0.2.2 | `e46cdfa21c105dbc0ebcc5e8273c92e680b4a9e8` | `sha256:7ee15009a7acd46fa40d5596fba64a4216a27c298e4758d361bb716ca1fab060` | [Подписанный выпуск](https://github.com/sapogov1978/AELEV-translation-provider/actions/runs/46161849534) |
| v0.2.1 | `846381021f53421d6046d8622c2b12e61277ffd7` | `sha256:9d1929bbf30c510f902b3ff2a80a905025ffe42ec915102d316385c02a9bcd9a` | [Отчёт](https://github.com/sapogov1978/AELEV-translation-provider/blob/79a9ecbb8b51c00c0a55785fa7e7bff850bea814/docs/audit/provider-release-v0.2.1-20261113.md) |

Результаты относятся к указанному образу и условиям проверки в отчёте.

### v0.2.2

Cosign подтвердил подпись манифеста. Для `linux/amd64` и `linux/arm64` проверены SBOM, происхождение сборки и штатный профиль исполнения. [Аудит исходников](https://github.com/sapogov1978/AELEV-translation-provider/actions/runs/46161667761) · [Публикация образа](https://github.com/sapogov1978/AELEV-translation-provider/actions/runs/46161849534)

На ARM64 контейнер достиг `healthy` с PEM-сертификатами. Три обращения к OpenAI по HTTPS/mTLS вернули HTTP 200. При сверке переводов проверены числовые связи, единицы измерения, URL, буквальные значения и отрицание. Подробный отчёт в AELEV находится по пути `docs/reports/translation-provider-v0.2.2-20261128.md`.

## Ранее проверенные интеграции

В clean-room Platform Infrastructure v1.1.7 проверялась готовность Translation Provider v0.1.1 через Unix-сокет. [Выпуск Platform Infrastructure v1.1.7](https://github.com/sapogov1978/AELEV-platform-infrastructure/releases/tag/v1.1.7)

14 ноября зафиксирован отдельный подписанный образ Translator worker. В сетевой проверке от 13 ноября и локальном прогоне с PEM от 24 ноября использовались другие образы worker. [Отчёт о подписанном worker](https://github.com/sapogov1978/AELEV-platform-infrastructure/blob/b9cb8b77be164fca879386f54d834fa36c023d1e/docs/audit/translator-worker-release-20261114.json)

## Проверка и публикация новой версии

Для проверок из корня репозитория нужны Python 3.13, Poetry 2.2.1 и Docker с BuildKit.

```sh
poetry install
poetry run ruff check .
poetry run ruff format --check .
poetry run pyright
poetry run pytest -q
docker build --target test .
docker build --target runtime .
```

На этапе сборки `verify-config` сверяет закреплённые параметры и хеш инструкции для модели. Сборка выполняется без ключа OpenAI.

При изменении модели или инструкции обновите `provider.lock.json`, хеш инструкции, идентификатор профиля исполнения и `CHANGELOG.md`. Проверьте качество нового профиля. Аннотированный тег `vX.Y.Z` запускает публикацию образа, SBOM, provenance и подписи. Проверяйте подпись у точного digest образа.

Для проверки опубликованного образа подтвердите его digest, доступ проекта к модели и квоту. Из корня репозитория в подготовленном окружении запустите `python3 tools/release_quality_smoke.py --image "$provider_image" --socket "$provider_socket" --output "$report_file"`. Задайте `provider_image` точной ссылкой `ghcr.io/…@sha256:…`, `provider_socket` путём к сокету проверяемого контейнера и `report_file` путём для отчёта. Тест использует ограниченный синтетический набор. Если нужен смысловой review, `--raw-output` сохраняет полные запросы и ответы этого набора. Результат `PASS` относится к автоматическим проверкам. Условие `semantic_review=REQUIRED_SEPARATELY` требует отдельно сверить смысл переводов. Завершите приёмку на паре с точным образом Translator worker. [Требования к выпуску](../SPEC.md#исполнение-cache-и-release-admission)
