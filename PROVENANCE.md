# Provenance

Репозиторий создан 2026-11-06 командой `git subtree split` из пути `services/infrastructure/translator-service` исходного репозитория `sapogov1978/AELEV`. Поэтому история provider-specific файлов до разделения остаётся доступной через обычный `git log`.

Первоначальная реализация Index Translate появилась в split-history commit `a131e818916e7e14de1985157d52cfab4f87ee6d`; дальнейшие исправления сохранены в последующих subtree commits. Первый самостоятельный commit удаляет чужую ответственность Translator и переименовывает provider-specific файлы, не переписывая прежние commits.

Материалы сравнительного эксперимента перенесены без изменения содержания в [архив эксперимента AELEV](https://github.com/sapogov1978/aelev/blob/main/docs/reports/audit/INDEX.md#translation-provider). Они являются историческим evidence выбора, а не активным runtime-контрактом. С 2026-11-09 активная поставка полностью отказалась от standalone weights/runtime в пользу закреплённого remote API profile.

## Происхождение TLS-кода

При добавлении mTLS в Translation Provider код проверки сертификатов и TLS-сервера взяли из репозитория Advance Screening Provider на коммите `1ca48561669be23915f692d2b6015f3383ff4fbb`. Код и тесты включили в репозиторий Translation Provider. Каждый провайдер собирает и выпускает свою версию этого кода самостоятельно.

Версия для Translation Provider и её тесты вошли в коммит `075f1e8005690f8010cb42fdd7a01cc435792109`. История решения сохранена в [ADR-0003](docs/adr/obsolete/00-PROVIDER-20261113-0003-independent-mtls-transport.md).
