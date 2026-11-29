# Antagram iOS — сборка IPA

Клиент Antagram собирается из [teamgram-ios](https://github.com/teamgram/teamgram-ios)
(форк Telegram-iOS, который умеет подключаться к своему серверу Teamgram) с нашими правками:

- `patch/antagram_patch.py` — адрес нашего сервера, название Antagram, иконка, сборка без подписи;
- `patch/icon/Plane.svg` — значок (белый муравей, оранжевый фон);
- `.github/workflows/build-ipa.yml` — сборка на macOS-раннере GitHub.

## Запуск

Actions → **Antagram IPA Build** → Run workflow → указать IP и порт сервера.
Готовый `Antagram.ipa` — в артефакте `Antagram-ipa`. IPA без подписи: ставится через
AltStore / Sideloadly / TrollStore (они подписывают своим Apple ID).

Telegram-iOS распространяется по лицензии GPL v2: если раздаёте IPA другим людям, по лицензии им нужно дать доступ и к исходникам правок.
