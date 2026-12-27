# Roadmap (proposed)

## Phase 1: clickable demo (this repo) — done, December 2026
Single HTML file, sample profiles, likes, matches, chat, coffee unlock and invite codes.

## Phase 1.5: test by hand (no code)
- Recruit 10 Boston founders and 5 angels in person.
- Match them yourself with a Google Form, and run 10 coffee chats.
- Measure: How many matches turn into a conversation? How many conversations turn into a coffee chat? Would people pay?

## Phase 2: real MVP (ON HOLD as of Dec 22, 2026)

**Status (Dec 27, 2026):** back on. The site lives at **pourr.me** and still shows the DEMO-BOS demo to visitors (`live: false`). Real accounts can be tested at **pourr.me/#live**.

**Done:** database, security rules, API, live mode in the page (sign-in, join, Discover, likes, matches, chat, coffee chats with reschedule, unmatch and report, invites, settings, admin tools), 73 database tests and 52 page tests.

**To restart, in order** (details in BACKEND.md, "On/off switch"):
1. Name: **Pourr** (picked Dec 22, 2026). Check the trademark before launch.
2. ~~Buy the domain and point the site at it.~~ Done: pourr.me (Namecheap, GitHub Student Pack, free until Dec 2027; renews about $24/yr).
3. ~~Supabase: set Site URL and Redirect URLs to the new address.~~ Done.
4. ~~Brevo: verify the domain, make a sender on it, generate a new SMTP key and paste it into Supabase.~~ Done: hello@pourr.me, DKIM and DMARC live.
5. ~~Apply `supabase/migrations/20261222_report_reason_inappropriate_language.sql`.~~ Applied Dec 27, 2026.
6. Test at pourr.me/#live (sign in, then a full match with a second account). Then flip `live` to `true` so plain pourr.me is the real app; the demo stays at pourr.me/#demo.
- Accounts with email login, using a company-domain email for founders.
- A database for profiles, likes, matches and messages.
- Real invite codes tied to the person who invited.
- Blocking and reporting.
- A lawyer's review of the "introductions only" model before launch.

## Phase 3: trust and scale
- ID verification before coffee chats.
- Smarter ranking: show founders investors whose check size and stage fit them.
- Events in Boston where matches meet in person.
- **Connections from invites (once the app grows):** use who invited whom to suggest people and allow warm introductions, like "Recommend to someone" for people you invited. Profiles already show "Invited by" as a first step.
