# Shark Core

Bot de Discord para la comunidad de programación Shark, creado con `discord.py 2.x` y SQLite3.

## Instalación

```bash
pip install -r requirements.txt
copy .env.example .env
```

Edita `.env` y pega tu token:

```env
DISCORD_TOKEN=tu_token
```

Luego inicia el bot:

```bash
python main.py
```

## Permisos recomendados

Activa estos intents en el Developer Portal:

- Server Members Intent
- Message Content Intent

Invita el bot con permisos de administrar canales, moderar miembros, banear, expulsar, gestionar mensajes, leer y enviar mensajes.

## Comandos principales

- `/config welcome-channel`
- `/config goodbye-channel`
- `/config logs-channel`
- `/config ticket-category`
- `/config announce-role`
- `/config prefix`
- `/config set-embed-color`
- `/config welcome-message`
- `/config goodbye-message`
- `/ticket-config`
- `/ticket-panel`
- `/announce`
- `/permission add`
- `/permission remove`
- `/permission list`
- `/panel`
- `/ban`, `/kick`, `/timeout`, `/untimeout`, `/warn`, `/warnings`, `/clear`
- `/ping`, `/serverinfo`, `/userinfo`, `/avatar`, `/help`, `/botinfo`

## Variables de bienvenida/despedida

- `{user}`
- `{mention}`
- `{server}`
- `{membercount}`
