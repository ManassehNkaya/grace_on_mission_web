# Source handoff

Prepared November 18, 2026. Source only: no deployment, external repository writes, DNS changes, payments or emails.

## Included experience

- Responsive homepage with Manasseh’s recent color studio portrait, unchanged facial features.
- Original supplied compact wordmark, classic serif headlines, navy and white with warm walnut accents.
- Psalm 23 mug/Bible/fireplace feature using the selected final image.
- Three editable opening reflection drafts with filtering and keyboard-accessible native reading dialogs.
- New matching apparel image for the concept collection. Inquiry CTA preselects the collection topic.
- Contact/prayer/collection form with real API persistence, consent validation, honeypot, origin boundary, request limits, and honest error feedback.
- Local Docker Compose setup with Nginx, FastAPI and PostgreSQL on separated networks.
- Git ignore rules, environment example, source-only GitHub CI checks, local tests and setup documentation.

## Asset provenance

`frontend/assets/manasseh-portrait.png` is the recent supplied color studio portrait “Centered portrait in warm gray studio.png”. No facial edits were made while building this website. The image is displayed with responsive CSS cropping.

`frontend/assets/wordmark.png` is the supplied logo artwork. `psalm-23-mug.png` is the selected final mug/Bible scene from this conversation. `collection.png` was generated for this website using the supplied wordmark as a reference: navy T-shirt and blush cap, warm walnut table, soft window light. These are concept images, not evidence of products in stock. The favicon is a simple temporary G in the brand color; replace it with your preferred small-format brand asset if desired.

## Verification actually completed

- JavaScript syntax check passed.
- API unit tests: four passed; separate PostgreSQL integration test skipped locally because no test PostgreSQL service was available.
- Desktop browser preview: portrait and all five image elements loaded, no horizontal overflow at the observed 1348px viewport, category filtering worked, reflection dialog opened/closed, collection topic preselected, and the frontend displayed an error when the preview had no API. It did not display false success.
- Responsive breakpoints and reduced-motion styles are included. A real mobile viewport was not browser-tested in this environment.
- Docker/Nginx/PostgreSQL runtime was not executed because Docker is unavailable here. CI includes a PostgreSQL service and Compose configuration validation; that workflow has not been run remotely.

## Intentional boundaries

The contact form stores inquiries; it does not send notifications. There is no public message-reading endpoint, admin UI, payment checkout, user account system, CMS or video hosting. The initial database schema is created at API startup; introduce versioned migrations before evolving it in production.

The `.openai/hosting.json` file is only a local static-preview hint and contains no Site identity or deployment credentials. It is not needed to run Docker Compose and can be removed when you adopt your own hosting workflow.

Follow README.md for setup, tests, privacy completion and your own deployment decisions. The source archive excludes test databases, temporary helpers, bytecode and credentials.
