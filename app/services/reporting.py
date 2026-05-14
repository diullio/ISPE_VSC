from __future__ import annotations

from weasyprint import HTML


def build_system_report_pdf(html_content: str, base_url: str | None = None) -> bytes:
    return HTML(string=html_content, base_url=base_url).write_pdf()