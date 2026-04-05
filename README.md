# Email Automation Pipeline

Gmail inbox processing with Claude AI classification and automated routing.

## Features

- Read emails from Gmail (OAuth2)
- Classify: invoice, support, newsletter, spam (Claude AI or keyword)
- Route actions: extract data, create ticket, archive, delete
- Telegram notifications for important items
- Scheduled runs (cron-friendly)

## Quick Start

```bash
python app.py scan --dry-run    # Preview classifications
python app.py scan              # Process and route
python app.py stats             # View processing summary
```

## Pipeline

```
Gmail Inbox → Read unread emails
    → Claude classifies each email
    → Route by category:
        invoice → Extract data → Google Sheets
        support → Create ticket → Telegram alert
        newsletter → Archive
        spam → Delete
```

## Tech Stack

- **Claude API** — Email classification and data extraction
- **Gmail API** — Email reading (google-api-python-client)
- **Telegram** — Notifications for important items
- **Forge Framework** — GmailClient + DocProcessor components

## Built With

[Forge Framework](https://github.com/Grawzerath/forge-framework)
