# Руководство пользователя AELEV Translation Provider

## Что умеет провайдер

Translator читает задания из Kafka и вызывает Translation Provider через `POST /v1/translate`. Провайдер получает текст и языки, обращается к модели через OpenAI Responses API и возвращает перевод в HTTP-ответе. Очереди и публикация результатов принадлежат Translator.

На вход подаётся текст длиной до 12 000 символов после удаления пробелов по краям. Провайдер принимает один сегмент за запрос и возвращает перевод и предупреждения в том же ответе. Приложение выбирает источник текста и место сохранения перевода.

## Что должен подготовить оператор

Установите Docker Engine на Linux или Docker Desktop на macOS. На машине, где будет работать контейнер, понадобится исходный репозиторий, ключ OpenAI с доступом к модели выбранной версии и исходящее HTTPS-подключение к `api.openai.com`. Все команды первого запуска выполняются в терминале этой машины.

Откройте терминал в корне клонированного `AELEVTranslationProvider`. Создайте `.env.local` из [шаблона `.env.example`](.env.example). Повторный запуск сохраняет содержимое существующего файла.

```sh
if [ ! -e .env.local ] && [ ! -L .env.local ]; then
    (umask 077; set -C; cat .env.example > .env.local)
fi
chmod 600 .env.local
```

В `.env.local` будет строка `OPENAI_API_KEY=REPLACE_WITH_OPENAI_API_KEY`. Откройте файл в редакторе и подставьте свой ключ после знака `=`. Файл исключён из Git.

## Первый запуск

Из корня `AELEVTranslationProvider` соберите образ и подготовьте файл ключа для контейнера.

```sh
docker build --target runtime -t aelev-translation-provider:local . &&
    credential_dir="$HOME/.config/aelev/translation-provider-local" &&
    install -d -m 700 "$credential_dir" &&
    install -m 640 -g "$(id -g)" .env.local "$credential_dir/credential.env"
```

Для приложения на том же Docker-хосте запустите провайдер через Unix-сокет. Файл ключа подключается к провайдеру, а приложение получает доступ к сокету через том `aelev-translation-socket`.

```sh
credential_dir="$HOME/.config/aelev/translation-provider-local"
docker volume create aelev-translation-socket &&
    docker run --detach --name aelev-translation-provider \
        --read-only --tmpfs /tmp:rw,size=64m,mode=1777 \
        --cap-drop ALL --security-opt no-new-privileges \
        --group-add "$(id -g)" \
        --mount "type=bind,source=$credential_dir/credential.env,target=/run/secrets/provider/credential.env,readonly" \
        --mount "type=volume,source=aelev-translation-socket,target=/run/aelev-translator" \
        aelev-translation-provider:local
```

Проверьте состояние контейнера. Если команда показывает `starting`, подождите несколько секунд и повторите её. Состояние `healthy` означает, что локальный сервис готов принимать запросы.

```sh
docker inspect --format '{{.State.Status}} {{.State.Health.Status}}' aelev-translation-provider
```

Отправьте первый перевод. Команда выполняет запрос из контейнера через тот же сокет, которым будет пользоваться приложение. Успешный запрос вызовет OpenAI и может расходовать квоту.

```sh
docker exec -i aelev-translation-provider python - <<'PY'
import httpx

transport = httpx.HTTPTransport(uds="/run/aelev-translator/translator.sock")
with httpx.Client(transport=transport, timeout=250) as client:
    response = client.post(
        "http://translation-provider/v1/translate",
        json={
            "schema_version": "1.0.0",
            "source_language": "en",
            "target_language": "ru",
            "text": "The package weighs 2 kilograms.",
        },
    )
    print(response.status_code, response.text)
    response.raise_for_status()
PY
```

Для остановки выполните `docker stop aelev-translation-provider`. Чтобы снова запустить этот контейнер, выполните `docker start aelev-translation-provider`.

## Как подключить своё приложение

Если приложение на том же Docker-хосте, добавьте к его контейнеру том `aelev-translation-socket` в режиме чтения. Для Docker Compose укажите монтирование в настройках своего сервиса и добавьте описание внешнего тома в корень файла.

```yaml
services:
  my-app:
    volumes:
      - aelev-translation-socket:/run/aelev-translator:ro
volumes:
  aelev-translation-socket:
    external: true
```

Настройте HTTP-клиент приложения на Unix-сокет `/run/aelev-translator/translator.sock` и отправляйте `POST /v1/translate` с `Content-Type: application/json`. В примере `my-app` замените именем своего сервиса. Если в контейнере установлен `curl`, запрос можно проверить из него.

```sh
curl --include --max-time 250 \
    --unix-socket /run/aelev-translator/translator.sock \
    --header 'Content-Type: application/json' \
    --data '{"schema_version":"1.0.0","source_language":"en","target_language":"ru","text":"The package weighs 2 kilograms."}' \
    http://translation-provider/v1/translate
```

Передавайте четыре поля из примера. `schema_version` имеет значение `1.0.0`. Языки указываются кодами, например `en`, `ru`, `de` или `fr`. Успешный ответ имеет HTTP-статус `200` и выглядит так.

```json
{
  "schema_version": "1.0.0",
  "translated_text": "Посылка весит 2 килограмма.",
  "warnings": ["MACHINE_TRANSLATION_UNVERIFIED"]
}
```

Результат находится в `translated_text`. Предупреждение `MACHINE_TRANSLATION_UNVERIFIED` означает, что перевод выполнен машиной. `UNCHANGED_OUTPUT` означает, что провайдер счёл перевод совпадающим с исходным текстом. При одинаковых кодах исходного и целевого языка это ожидаемый результат. [Схема запроса и ответа](contracts/opaque-translation-v1.json)

Проверку готовности можно настроить на `GET /healthz` через то же подключение. Ответ `200` с `{"status":"ok"}` подтверждает готовность провайдера. Доступ к модели и квота проверяются при первом переводе.

### Независимый сетевой запуск

На хосте провайдера подготовьте образ и файл ключа по первому блоку команд из раздела [«Первый запуск»](#первый-запуск). Поместите TLS-файлы в `$HOME/.config/aelev/translation-provider-local/tls` и создайте в этом каталоге `transport.json` по примеру ниже. В `certificate_lifecycle_config` укажите путь к подготовленному файлу настроек **внутри контейнера**. [Состав TLS-файлов](docs/adr/00-PROVIDER-20261124-0004-owner-managed-mtls-lifecycle.md#decision)

```json
{"schema_version":1,"transport":"mtls","listen_host":"0.0.0.0","listen_port":18487,"certificate_lifecycle_config":"/run/secrets/compute-provider/lifecycle.json"}
```

Запустите контейнер на этом хосте. UID `10001` внутри контейнера должен иметь доступ на чтение к сетевым файлам, включая серверный ключ.

```sh
credential_dir="$HOME/.config/aelev/translation-provider-local"
test -f "$credential_dir/tls/transport.json" &&
    docker run --detach --name aelev-translation-provider \
        --publish 18487:18487 \
        --read-only --tmpfs /tmp:rw,size=64m,mode=1777 \
        --cap-drop ALL --security-opt no-new-privileges \
        --group-add "$(id -g)" \
        --mount "type=bind,source=$credential_dir/credential.env,target=/run/secrets/provider/credential.env,readonly" \
        --mount "type=bind,source=$credential_dir/tls,target=/run/secrets/compute-provider,readonly" \
        aelev-translation-provider:local
```

На стороне приложения укажите HTTPS-адрес провайдера, клиентский сертификат с ключом и доверенный сертификат центра выдачи. Используйте `POST /v1/translate` для перевода и `GET /healthz` для проверки готовности.

## Ошибки и что делать

При проблеме с первым запуском проверьте состояние контейнера и его последние сообщения.

```sh
docker ps -a --filter name=aelev-translation-provider
docker logs --tail 50 aelev-translation-provider
```

| Что видно | Что это значит и что проверить |
|---|---|
| `PROVIDER_CREDENTIAL_UNREADABLE` в журнале | Контейнеру недоступен ключ. Проверьте файл, путь монтирования и строку `OPENAI_API_KEY`. В ней должен быть действующий ключ вместо значения из шаблона. |
| Клиент не может открыть Unix-сокет | Проверьте состояние контейнера, путь к сокету и подключение одного и того же тома к приложению и провайдеру. |
| `PROVIDER_TRANSPORT_CONFIG_INVALID` в журнале | Проверьте сетевые настройки на хосте провайдера. Для первого запуска через Unix-сокет используйте команды из этого руководства без монтирования сетевых настроек. |
| `503 PROVIDER_NOT_READY` на `GET /healthz` | Провайдер ещё не готов. Проверьте статус и журнал контейнера. Для сетевого подключения также проверьте его конфигурацию TLS. |
| `404` или `405` | Проверьте путь и метод. Для перевода используется `POST /v1/translate`, для проверки готовности используется `GET /healthz`. |
| `422 TRANSLATOR_REQUEST_INVALID` или ошибка разбора JSON | Проверьте синтаксис JSON, четыре обязательных поля, версию `1.0.0` и длину текста. |
| `422 TRANSLATOR_UNSUPPORTED_SOURCE_LANGUAGE` или `TRANSLATOR_UNSUPPORTED_TARGET_LANGUAGE` | Провайдер не поддерживает указанный код языка. Проверьте исходный или целевой язык соответственно. |
| `422 TRANSLATOR_EMPTY_OUTPUT` или `TRANSLATOR_CONTROL_TOKEN_LEAK` | Модель вернула пустой ответ или служебные метки. Попробуйте отправить более короткий цельный сегмент. |
| `413 PROVIDER_REQUEST_TOO_LARGE` или `408 PROVIDER_REQUEST_DEADLINE_EXCEEDED` | Размер тела превысил 256 КиБ или его передача заняла больше 10 секунд. Уменьшите запрос или проверьте канал передачи. |
| `503 PROVIDER_DEADLINE_EXCEEDED` | Истекло время ожидания перевода. Уменьшите сегмент или повторите запрос с паузой. |
| `503 PROVIDER_OUTPUT_LIMIT_EXCEEDED` | Модель не завершила ответ либо перевод превысил допустимый размер. Разбейте исходный текст на более короткие цельные сегменты. |
| `503 PROVIDER_RUNTIME_UNAVAILABLE` | Проверьте исходящее подключение и запись `provider_upstream_failed` в журнале. `invalid_api_key` указывает на ключ, `insufficient_quota` на квоту проекта, а `rate_limit_exceeded` на слишком частые запросы. |
| `503 PROVIDER_RUNTIME_RESPONSE_INVALID` | Провайдер не смог принять ответ OpenAI. Проверьте журнал. При повторении передайте сопровождающему код ошибки и время запроса. |
| Ошибка при установлении HTTPS-соединения или `503 PROVIDER_TLS_IDENTITY_UNAVAILABLE` | Это отказ сетевого подключения. Проверьте адрес, доверенный центр выдачи и данные клиента у администратора сетевого размещения. |

Если вы изменили ключ после первого запуска одного контейнера, сохраните его в `.env.local` и пересоздайте контейнер. Выполните `docker stop aelev-translation-provider` и `docker rm aelev-translation-provider`, затем повторите блок команд из раздела [«Первый запуск»](#первый-запуск).
