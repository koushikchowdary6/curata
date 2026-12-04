# Connect Gmail

1. Enable the Gmail API in a Google Cloud project. Configure the OAuth consent screen, add your account as a test user if the app is in testing, and create a Web application OAuth client. Register `https://developers.google.com/oauthplayground` as an authorized redirect URI.
2. In [Google OAuth Playground](https://developers.google.com/oauthplayground), open settings and select **Use your own OAuth credentials**. Enter that client's ID and secret there. Authorize `https://www.googleapis.com/auth/gmail.readonly` and `https://www.googleapis.com/auth/gmail.send` for your mailbox. Exchange the authorization code for tokens.
3. Set `CURATA_MODE=gmail` and supply the access token through `CURATA_GMAIL_TOKEN` in your shell environment. In PowerShell 7 use the commands below to avoid placing the token in command history. Curata reads the access token only. Repeat the exchange or refresh through Playground when it expires.
4. Set `CURATA_DATA_DIR` to a private directory outside the checkout, or use the default `~/.curata`. The Gmail backend uses its `gmail` subdirectory. After the first run, optionally create `gmail/preferences.txt` there with one sentence suitable for inclusion in outgoing replies. Drafts are stored locally in plaintext.
5. Run `curata ask "digest"`, `curata ask "draft THREAD_ID"`, then `curata ask "send DRAFT_ID"` to review. Check the recipient before confirming. Gmail replies target the sender in From. Lists, Reply-To overrides and reply-all are unsupported.

```powershell
$env:CURATA_MODE = 'gmail'
$env:CURATA_GMAIL_TOKEN = Read-Host -MaskInput 'Gmail access token'
curata ask "digest"
```

[Google's Gmail scopes](https://developers.google.com/workspace/gmail/api/auth/scopes)
