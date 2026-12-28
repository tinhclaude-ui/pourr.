# Sign-in emails

Paste these into Supabase: **Authentication → Emails → Templates**.

| Supabase template | File | Subject |
|---|---|---|
| Confirm signup (new people) | `confirm-signup.html` | Your Pourr code |
| Magic link (Supabase's name; it's the sign-in code for returning people) | `sign-in-code.html` | Your Pourr sign-in code |

Built for email apps: tables, inline styles, system fonts (email apps ignore web fonts), no images.
`{{ .Token }}` (the code) and `{{ .Email }}` are filled in by Supabase. Because the templates show `{{ .Token }}` and no link, Supabase sends a code that people type into pourr.me.
