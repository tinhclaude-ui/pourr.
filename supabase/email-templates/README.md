# Sign-in emails

Paste these into Supabase: **Authentication → Emails → Templates**.

| Supabase template | File | Subject |
|---|---|---|
| Confirm signup (new people) | `confirm-signup.html` | Welcome to Pourr, confirm your email |
| Magic link (Supabase's name; it's the sign-in link for returning people) | `sign-in-link.html` | Your Pourr sign-in link |

Built for email apps: tables, inline styles, system fonts (email apps ignore web fonts), no images.
`{{ .ConfirmationURL }}` and `{{ .Email }}` are filled in by Supabase.
