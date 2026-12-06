# Gmail OAuth setup (one-time, ~10 minutes)
1. https://console.cloud.google.com -> create a new project ("PhishLens").
2. APIs & Services -> Library -> search "Gmail API" -> Enable.
3. APIs & Services -> OAuth consent screen -> User type: External -> fill app name + your email -> Save.
   Under "Test users" ADD YOUR OWN GMAIL ADDRESS (and your teammate's). Leave publishing status = Testing.
4. APIs & Services -> Credentials -> Create credentials -> OAuth client ID -> Application type: **Web application**.
   Authorized redirect URI (exactly): `http://127.0.0.1:5000/gmail/callback`
5. Download the JSON, rename it to `client_secret.json`, put it in the project folder (next to app.py).
6. `pip install -r requirements.txt`, then `python app.py`.
7. Open **http://127.0.0.1:5000** (NOT localhost - the login cookie breaks) -> Connect Gmail.
   Google shows "app isn't verified" -> Advanced -> Go to PhishLens (unsafe) -> Allow. This is normal in Testing mode.
Scope used: gmail.readonly (the app can never send, delete or modify mail).
Never share client_secret.json / token.json or push them to GitHub.
