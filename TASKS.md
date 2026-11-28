# Задачи AELEV Translation Provider

## Что уже проверено

- [x] **Выпуск v0.2.2 с PEM-сертификатами.** Подписанный образ для AMD64 и ARM64 опубликован. На точном ARM64-образе выполнены три реальных перевода по HTTPS/mTLS через OpenAI. [Документация выпуска](docs/releases.md#v022).
- [x] **Сборка и реальные переводы.** Подписанный образ v0.2.1 собран для AMD64 и ARM64. На ARM64 прошли 20 переводов через OpenAI с проверкой смысла и обмен по HTTPS/mTLS с образом кандидата Translator worker. [Отчёт v0.2.1](https://github.com/sapogov1978/AELEV-translation-provider/blob/79a9ecbb8b51c00c0a55785fa7e7bff850bea814/docs/audit/provider-release-v0.2.1-20261113.md).
- [x] **Запуск с PEM-сертификатами.** 24 ноября provider и worker собрали и запустили на ARM64. Provider достиг `healthy`, а worker успешно подключился по Unix-сокету и по HTTPS/mTLS из другой сети. Для этой проверки использовали локальные образы и проверяли транспорт. [Протокол запуска](https://github.com/sapogov1978/AELEV-platform-infrastructure/blob/b9cb8b77be164fca879386f54d834fa36c023d1e/docs/audit/translation-local-native-pair-20261124.json).

На стороне провайдера настраивается его HTTP-интерфейс. Адрес провайдера задаётся у Translator worker, а Kafka и очереди настраиваются в Translator. [Руководство по сетевому запуску](USER_MANUAL.md#независимый-сетевой-запуск)
