# Sign-in emails

Paste these into Supabase: **Authentication → Emails → Templates**.

| Supabase template | File | Subject |
|---|---|---|
| Confirm signup (new people) | `confirm-signup.html` | Welcome to Pourr, confirm your email |
| Magic link (Supabase's name; it's the sign-in link for returning people) | `sign-in-link.html` | Your Pourr sign-in link |

Built for email apps: tables, inline styles, system fonts (email apps ignore web fonts), no images.
`{{ .SiteURL }}`, `{{ .TokenHash }}` and `{{ .Email }}` are filled in by Supabase. The button links straight to pourr.me (`?token_hash=…`), and the page finishes sign-in itself, so nobody passes through supabase.co. The email also shows `{{ .Token }}`, a backup code for when someone opens the email on a different device than the one where they typed their email. This needs **Site URL** set to `https://pourr.me` under Authentication → URL Configuration.
