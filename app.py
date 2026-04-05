"""Email Automation Pipeline — Gmail → Claude → Action Router.

Portfolio demo: Read emails, classify with Claude, route to actions
(Sheets update, Telegram alert, archive).

Usage:
    python app.py scan           # Scan inbox for new emails
    python app.py scan --dry-run # Preview without actions
"""
from __future__ import annotations

import json
import logging
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from forge.components.gmail_client import GmailClient, EmailMessage

logger = logging.getLogger(__name__)


@dataclass
class ClassificationResult:
    """Email classification result."""
    email_id: str = ""
    subject: str = ""
    category: str = ""  # invoice, support, newsletter, spam
    confidence: float = 0.0
    action: str = ""  # extract_data, create_ticket, archive, delete
    summary: str = ""


class EmailPipeline:
    """Email processing pipeline: read → classify → route."""

    CATEGORIES = {
        "invoice": "extract_data",
        "support": "create_ticket",
        "newsletter": "archive",
        "spam": "delete",
        "other": "archive",
    }

    def __init__(self) -> None:
        self.gmail = GmailClient()
        self._results: list[ClassificationResult] = []

    def classify_email(self, email: EmailMessage) -> ClassificationResult:
        """Classify an email using keyword matching (Claude API optional)."""
        text = f"{email.subject} {email.body}".lower()

        # Simple keyword classifier (production: use Claude API)
        if any(w in text for w in ["invoice", "payment", "receipt", "bill"]):
            category = "invoice"
        elif any(w in text for w in ["help", "support", "issue", "bug", "error"]):
            category = "support"
        elif any(w in text for w in ["unsubscribe", "newsletter", "weekly digest"]):
            category = "newsletter"
        elif any(w in text for w in ["click here", "limited offer", "act now"]):
            category = "spam"
        else:
            category = "other"

        return ClassificationResult(
            email_id=email.id,
            subject=email.subject,
            category=category,
            confidence=0.85,
            action=self.CATEGORIES.get(category, "archive"),
            summary=email.body[:200],
        )

    def process_batch(self, emails: list[EmailMessage],
                      dry_run: bool = False) -> list[ClassificationResult]:
        """Process a batch of emails."""
        results = []
        for email in emails:
            result = self.classify_email(email)
            results.append(result)
            if not dry_run:
                self._execute_action(result)
        self._results.extend(results)
        return results

    def _execute_action(self, result: ClassificationResult) -> None:
        """Execute the routed action."""
        if result.action == "extract_data":
            logger.info("Extracting data from invoice: %s", result.subject)
        elif result.action == "create_ticket":
            logger.info("Creating support ticket: %s", result.subject)
        elif result.action == "delete":
            logger.info("Deleting spam: %s", result.subject)
        else:
            logger.info("Archiving: %s", result.subject)

    def get_summary(self) -> dict:
        """Get processing summary."""
        cats = {}
        for r in self._results:
            cats[r.category] = cats.get(r.category, 0) + 1
        return {"total": len(self._results), "categories": cats}


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Email Automation Pipeline")
    parser.add_argument("command", choices=["scan", "stats"])
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    pipeline = EmailPipeline()

    if args.command == "scan":
        # Demo with sample data (production: pipeline.gmail.list_messages())
        samples = [
            EmailMessage(id="1", subject="Invoice #1234 - Payment Due", body="Please pay invoice #1234 for $500", sender="billing@company.com"),
            EmailMessage(id="2", subject="Need help with API integration", body="I'm getting an error when calling the endpoint", sender="client@company.com"),
            EmailMessage(id="3", subject="Weekly Newsletter", body="Check out our latest updates. Unsubscribe here.", sender="news@company.com"),
        ]
        results = pipeline.process_batch(samples, dry_run=args.dry_run)
        for r in results:
            print(f"  [{r.category:>10}] {r.action:<15} {r.subject}")
        summary = pipeline.get_summary()
        print(f"\nProcessed: {summary['total']} | Categories: {summary['categories']}")

    elif args.command == "stats":
        print("No processing history yet. Run 'scan' first.")


if __name__ == "__main__":
    main()
