import json
import os
from datetime import datetime
from pathlib import Path
from typing import List
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

# ==============================================================================
# 1. STRUCTURED OUTPUT SCHEMAS
# ==============================================================================

class Story(BaseModel):
    headline: str = Field(description="Punchy, newspaper-style headline")
    subhead: str = Field(description="One-sentence summary deck below the headline")
    source_name: str = Field(description="Primary reporting outlet (e.g., BleepingComputer, Krebs, CISA)")
    source_url: str = Field(description="Direct URL to the reporting article")
    summary: str = Field(description="2-3 sentence concise broadsheet report")
    deep_dive: str = Field(description="Extended technical context, IOCs, or strategic impact shown when expanded")
    severity: str = Field(description="CRITICAL, HIGH, MEDIUM, or INDUSTRY")
    tags: List[str] = Field(description="2-3 short tags like 'Ransomware', 'Zero-Day', 'M&A', 'Identity'")

class CveEntry(BaseModel):
    cve_id: str = Field(description="CVE identifier, e.g., CVE-2026-12345")
    vendor_product: str = Field(description="Affected vendor and product")
    cvss_score: str = Field(description="CVSS v3/v4 score or 'Unscored'")
    exploited_in_wild: bool = Field(description="True if actively exploited or on CISA KEV")
    remediation: str = Field(description="Patch version or mitigation step")

class DailyEdition(BaseModel):
    edition_date: str = Field(description="Formatted date, e.g., Monday, November 23, 2026")
    editor_note: str = Field(description="One-line front-page ticker summary of today's threat landscape")
    lead_and_ma: List[Story] = Field(description="1 lead story + 2-3 major M&A, funding, or executive news items")
    breaches_and_attacks: List[Story] = Field(description="3-4 recent data breaches, ransomware attacks, or APT campaigns")
    vulnerabilities: List[Story] = Field(description="3-4 critical zero-days, patch advisories, or exploit disclosures")
    cve_table: List[CveEntry] = Field(description="4-6 notable CVEs highlighted in today's news for the technical table")
    defense_and_policy: List[Story] = Field(description="3-4 vendor product updates, CISA directives, or regulatory updates")

# ==============================================================================
# 2. FETCH & STRUCTURE LIVE CYBERSECURITY NEWS
# ==============================================================================

def generate_digest() -> DailyEdition:
    client = genai.Client()
    today_str = datetime.now().strftime("%A, %B %d, %Y")

    prompt = f"""
    You are the Managing Editor of 'The Cyber Dispatch', a daily cybersecurity broadsheet newspaper.
    Today's date is {today_str}.

    Search the web for the most significant cybersecurity news from the past 24 to 48 hours.
    Cover:
    1. Major cybersecurity mergers, acquisitions, funding rounds, or executive shifts (Lead & M&A).
    2. Confirmed data breaches, ransomware incidents, and nation-state intrusion campaigns.
    3. Newly disclosed critical vulnerabilities, zero-days, and CISA Known Exploited Vulnerabilities (KEV) additions.
    4. Enterprise defense updates, identity security releases, and regulatory/policy shifts.

    Ensure every story includes accurate technical context in 'deep_dive' (such as affected versions, attack vectors, or business/resilience impact) so readers who expand the section get real analytical depth.
    """

    print(f"[{datetime.now().strftime('%H:%M:%S')}] Querying Gemini with Google Search grounding...")

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            tools=[{"google_search": {}}],
            response_mime_type="application/json",
            response_schema=DailyEdition,
            temperature=0.3,
        ),
    )

    edition = DailyEdition.model_validate_json(response.text)

    grounding_meta = response.candidates[0].grounding_metadata
    if grounding_meta and grounding_meta.web_search_queries:
        print(f"Search queries executed: {grounding_meta.web_search_queries}")

    return edition

# ==============================================================================
# 3. SAVE JSON & INJECT INTO HTML TEMPLATE
# ==============================================================================

def build_newspaper(edition: DailyEdition):
    base_dir = Path(__file__).parent
    json_path = base_dir / "news_data.json"
    template_path = base_dir / "template.html"
    output_html_path = base_dir / "index.html"

    json_str = edition.model_dump_json(indent=2)
    json_path.write_text(json_str, encoding="utf-8")
    print(f"Saved structured JSON to {json_path}")

    if not template_path.exists():
        raise FileNotFoundError(f"Missing {template_path}")

    html = template_path.read_text(encoding="utf-8")
    injection_script = f"<script>window.CYBER_DISPATCH_DATA = {json_str};</script>"

    if "<!-- DATA_INJECTION_POINT -->" not in html:
        raise ValueError("<!-- DATA_INJECTION_POINT --> marker not found in template.html")

    final_html = html.replace("<!-- DATA_INJECTION_POINT -->", injection_script)
    output_html_path.write_text(final_html, encoding="utf-8")
    print(f"Built standalone newspaper at {output_html_path}")

if __name__ == "__main__":
    daily_edition = generate_digest()
    build_newspaper(daily_edition)
