"""
AI Analysis Service - Uses Anthropic Claude for intelligent label analysis
"""
import json
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class AIAnalysisService:
    """AI-powered food label analysis using Claude"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self._client = None

    def _get_client(self):
        if not self._client and self.api_key:
            try:
                import anthropic
                self._client = anthropic.Anthropic(api_key=self.api_key)
            except Exception as e:
                logger.warning(f"Anthropic client init failed: {e}")
        return self._client

    def analyze_label(
        self,
        extracted_fields: Dict[str, Any],
        compliance_results: Dict[str, Any],
        raw_text: str,
    ) -> str:
        """Generate AI-powered compliance analysis and suggestions"""
        client = self._get_client()
        if not client:
            return self._fallback_analysis(compliance_results)

        prompt = f"""You are an expert food label compliance auditor specializing in Sri Lankan food labeling regulations (Food (Labelling & Advertising) Regulations No. 1 of 2005).

Analyze the following food label data and provide a professional compliance report:

EXTRACTED LABEL DATA:
{json.dumps(extracted_fields, indent=2, default=str)}

COMPLIANCE CHECK RESULTS:
- Overall Status: {compliance_results.get('overall_status')}
- Compliance Score: {compliance_results.get('compliance_score')}%
- Missing Fields: {compliance_results.get('missing_fields')}
- Warnings: {compliance_results.get('warnings')}

RAW OCR TEXT (first 500 chars):
{raw_text[:500] if raw_text else 'N/A'}

Provide a concise professional analysis (200-300 words) covering:
1. Overall compliance assessment
2. Key issues found
3. Priority fixes needed
4. Regulatory risk level (Low/Medium/High)
5. Specific recommendations for Sri Lankan market compliance

Be specific and actionable. Focus on Sri Lankan trilingual requirements (Sinhala, Tamil, English)."""

        try:
            message = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=600,
                messages=[{"role": "user", "content": prompt}],
            )
            return message.content[0].text
        except Exception as e:
            logger.error(f"AI analysis error: {e}")
            return self._fallback_analysis(compliance_results)

    def generate_suggestions(
        self, missing_fields: list, compliance_score: float
    ) -> list:
        """Generate AI-powered specific suggestions"""
        client = self._get_client()
        if not client:
            return []

        try:
            prompt = f"""For a food label with {compliance_score:.0f}% compliance score and these missing elements: {missing_fields}

Generate 3-5 specific, actionable improvement suggestions for Sri Lankan food label compliance.
Return as a JSON array of strings. Example: ["Add Sinhala translation of product name", "Include EAN-13 barcode"]
Only return the JSON array, no other text."""

            message = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=300,
                messages=[{"role": "user", "content": prompt}],
            )
            text = message.content[0].text.strip()
            return json.loads(text)
        except Exception as e:
            logger.error(f"AI suggestions error: {e}")
            return []

    def _fallback_analysis(self, compliance_results: Dict) -> str:
        score = compliance_results.get("compliance_score", 0)
        status = compliance_results.get("overall_status", "UNKNOWN")
        missing = compliance_results.get("missing_fields", [])

        risk = "High" if score < 50 else ("Medium" if score < 75 else "Low")

        analysis = f"""COMPLIANCE ANALYSIS REPORT

Overall Status: {status} | Compliance Score: {score:.1f}% | Risk Level: {risk}

This food label has been evaluated against Sri Lankan food labeling regulations (Food (Labelling & Advertising) Regulations No. 1 of 2005).

"""
        if missing:
            analysis += f"CRITICAL MISSING ELEMENTS ({len(missing)} found):\n"
            for field in missing[:5]:
                analysis += f"  • {field.replace('_', ' ').title()} - Required by regulation\n"
            analysis += "\n"

        if score >= 80:
            analysis += "The label demonstrates good overall compliance with most regulatory requirements. Minor improvements recommended for full compliance.\n"
        elif score >= 60:
            analysis += "The label shows moderate compliance but requires significant improvements before market approval. Priority attention needed for missing mandatory fields.\n"
        else:
            analysis += "URGENT: This label has critical compliance issues. It does not meet minimum Sri Lankan food labeling standards. Immediate revision required before distribution.\n"

        analysis += "\nSRI LANKAN SPECIFIC REQUIREMENTS:\n"
        analysis += "  • Trilingual labeling (Sinhala, Tamil, English) is mandatory\n"
        analysis += "  • Net weight must be in metric (SI) units\n"
        analysis += "  • Manufacturer address must include Sri Lanka or country of origin\n"

        return analysis
