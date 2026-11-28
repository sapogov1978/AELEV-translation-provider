# ADR AELEV Translation Provider

Действующие решения Translation Provider. Полностью заменённые документы перечислены в [архиве](obsolete/README.md).

| ADR | Статус | Решение |
|---|---|---|
| [00-PROVIDER-20261109-0002-remote-domain-preserving-translation](00-PROVIDER-20261109-0002-remote-domain-preserving-translation.md) | Принят | OpenAI Responses API по прямому HTTPS, без standalone-модели, с domain-preserving prompt |
| [00-PROVIDER-20261124-0004-owner-managed-mtls-lifecycle](00-PROVIDER-20261124-0004-owner-managed-mtls-lifecycle.md) | Принят | Доставка PEM-сертификатов и проверка отчёта об их обновлении |
| [00-PROVIDER-20261128-0005-opaque-boundary-and-transport](00-PROVIDER-20261128-0005-opaque-boundary-and-transport.md) | Принят | Граница ответственности, контракт v1, HTTPS/mTLS, совместимость с Unix-сокетом и допуск выпуска |

История standalone model selection хранится отдельно в [архив эксперимента AELEV](https://github.com/sapogov1978/aelev/blob/main/docs/reports/audit/INDEX.md#translation-provider) и не является активным runtime-контрактом.
