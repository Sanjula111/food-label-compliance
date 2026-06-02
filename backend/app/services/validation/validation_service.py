"""
Validation Service - Sri Lankan Food Label Compliance Engine
Based on Food (Labelling & Advertising) Regulations No. 1 of 2005
"""
import re
from typing import Dict, List, Optional, Any, Tuple


# Default checklist rules for Sri Lankan regulations
DEFAULT_RULES = [
    {
        "rule_key": "product_name",
        "rule_name": "Product Name",
        "description": "The product must have a clearly visible product name",
        "category": "mandatory",
        "severity": "error",
        "regulation_ref": "SLS 1: Section 3.1",
    },
    {
        "rule_key": "ingredients",
        "rule_name": "Ingredients List",
        "description": "Complete list of ingredients in descending order by weight",
        "category": "mandatory",
        "severity": "error",
        "regulation_ref": "SLS 1: Section 3.2",
    },
    {
        "rule_key": "expiry_date",
        "rule_name": "Expiry / Best Before Date",
        "description": "Date of minimum durability must be clearly marked",
        "category": "mandatory",
        "severity": "error",
        "regulation_ref": "SLS 1: Section 3.5",
    },
    {
        "rule_key": "manufacturing_date",
        "rule_name": "Manufacturing Date",
        "description": "Date of manufacture or production must be stated",
        "category": "mandatory",
        "severity": "error",
        "regulation_ref": "SLS 1: Section 3.5",
    },
    {
        "rule_key": "net_weight",
        "rule_name": "Net Weight / Volume",
        "description": "Net quantity of contents in SI units",
        "category": "mandatory",
        "severity": "error",
        "regulation_ref": "SLS 1: Section 3.3",
    },
    {
        "rule_key": "manufacturer_name",
        "rule_name": "Manufacturer Name",
        "description": "Name and address of manufacturer, packer or distributor",
        "category": "mandatory",
        "severity": "error",
        "regulation_ref": "SLS 1: Section 3.4",
    },
    {
        "rule_key": "manufacturer_address",
        "rule_name": "Manufacturer Address",
        "description": "Complete address of manufacturer",
        "category": "mandatory",
        "severity": "error",
        "regulation_ref": "SLS 1: Section 3.4",
    },
    {
        "rule_key": "nutrition_facts",
        "rule_name": "Nutrition Information Panel",
        "description": "Nutrition facts table with energy, protein, fat, carbs",
        "category": "mandatory",
        "severity": "error",
        "regulation_ref": "Food (Labelling) Reg. 2005",
    },
    {
        "rule_key": "barcode",
        "rule_name": "Barcode",
        "description": "Valid EAN-13 or EAN-8 barcode",
        "category": "recommended",
        "severity": "warning",
        "regulation_ref": "Trade standards",
    },
    {
        "rule_key": "batch_number",
        "rule_name": "Batch / Lot Number",
        "description": "Batch or lot identification code for traceability",
        "category": "mandatory",
        "severity": "warning",
        "regulation_ref": "SLS 1: Section 3.6",
    },
    {
        "rule_key": "sinhala_language",
        "rule_name": "Sinhala Language",
        "description": "Label must contain Sinhala text as per trilingual requirements",
        "category": "mandatory",
        "severity": "error",
        "regulation_ref": "Food (Labelling) Reg. 2005 - Trilingual",
    },
    {
        "rule_key": "tamil_language",
        "rule_name": "Tamil Language",
        "description": "Label must contain Tamil text as per trilingual requirements",
        "category": "mandatory",
        "severity": "error",
        "regulation_ref": "Food (Labelling) Reg. 2005 - Trilingual",
    },
    {
        "rule_key": "english_language",
        "rule_name": "English Language",
        "description": "Label must contain English text",
        "category": "mandatory",
        "severity": "error",
        "regulation_ref": "Food (Labelling) Reg. 2005 - Trilingual",
    },
    {
        "rule_key": "warnings",
        "rule_name": "Allergen Warnings",
        "description": "Allergen and warning declarations",
        "category": "recommended",
        "severity": "warning",
        "regulation_ref": "SLS allergen labeling",
    },
    {
        "rule_key": "storage_instructions",
        "rule_name": "Storage Instructions",
        "description": "Storage conditions and instructions",
        "category": "recommended",
        "severity": "info",
        "regulation_ref": "Best practice",
    },
]


SUGGESTIONS = {
    "product_name": "Add a clearly visible product name at the top of the label",
    "ingredients": "Add a complete ingredients list in descending order by weight (e.g., 'Ingredients: Sugar, Flour, Water...')",
    "expiry_date": "Add expiry/best before date in format DD/MM/YYYY (e.g., 'Best Before: 31/12/2025')",
    "manufacturing_date": "Add manufacturing date in format DD/MM/YYYY (e.g., 'Mfd: 01/01/2025')",
    "net_weight": "Add net weight/volume in SI units (e.g., 'Net Weight: 500g' or 'Net Volume: 1L')",
    "manufacturer_name": "Add the full legal name of the manufacturer or distributor",
    "manufacturer_address": "Add the complete address including street, city and country",
    "nutrition_facts": "Add a nutrition information panel showing energy, protein, fat, carbohydrates, and sugar per 100g",
    "barcode": "Add an EAN-13 barcode for product identification",
    "batch_number": "Add a batch/lot number for product traceability (e.g., 'Batch: A123456')",
    "sinhala_language": "Add Sinhala (සිංහල) translations of key label information as required by Sri Lankan law",
    "tamil_language": "Add Tamil (தமிழ்) translations of key label information as required by Sri Lankan law",
    "english_language": "Ensure all key information is available in English",
    "warnings": "Add allergen information if applicable (e.g., 'Contains: Nuts, Gluten, Dairy')",
    "storage_instructions": "Add storage instructions (e.g., 'Store in a cool, dry place' or 'Refrigerate after opening')",
}


class ValidationEngine:
    """Core validation engine for food label compliance"""

    def validate(
        self,
        extracted_fields: Dict[str, Any],
        languages_detected: List[str],
        active_rules: Optional[List[Dict]] = None,
    ) -> Dict[str, Any]:
        rules = active_rules or DEFAULT_RULES
        checklist_results = []
        missing_fields = []
        warnings = []
        errors = []

        for rule in rules:
            result = self._check_rule(rule, extracted_fields, languages_detected)
            checklist_results.append(result)

            if result["status"] == "fail":
                errors.append(rule["rule_name"])
                if rule["severity"] == "error":
                    missing_fields.append(rule["rule_key"])
            elif result["status"] == "warning":
                warnings.append(f"{rule['rule_name']}: {result.get('message', 'Needs attention')}")

        # Calculate compliance score
        total = len(rules)
        passed = sum(1 for r in checklist_results if r["status"] == "pass")
        warned = sum(1 for r in checklist_results if r["status"] == "warning")
        compliance_score = ((passed + warned * 0.5) / total * 100) if total > 0 else 0

        # Determine overall status
        critical_fails = [
            r for r in checklist_results
            if r["status"] == "fail" and r["severity"] == "error"
        ]

        if len(critical_fails) == 0:
            overall_status = "PASS" if len(warnings) == 0 else "WARNING"
        elif len(critical_fails) <= 2:
            overall_status = "WARNING"
        else:
            overall_status = "FAIL"

        # Generate suggestions
        suggestions = [
            SUGGESTIONS[r["rule_key"]]
            for r in checklist_results
            if r["status"] in ("fail", "warning") and r["rule_key"] in SUGGESTIONS
        ]

        return {
            "overall_status": overall_status,
            "compliance_score": round(compliance_score, 1),
            "checklist_results": checklist_results,
            "missing_fields": missing_fields,
            "warnings": warnings,
            "suggestions": suggestions,
        }

    def _check_rule(
        self, rule: Dict, fields: Dict[str, Any], languages: List[str]
    ) -> Dict[str, Any]:
        key = rule["rule_key"]
        result = {
            "rule_key": key,
            "rule_name": rule["rule_name"],
            "category": rule.get("category", "mandatory"),
            "severity": rule.get("severity", "error"),
            "regulation_ref": rule.get("regulation_ref", ""),
            "status": "fail",
            "found_value": None,
            "message": None,
        }

        # Language checks
        if key == "sinhala_language":
            has_sinhala = (
                "sinhala" in languages
                or bool(fields.get("sinhala_text"))
                or bool(re.search(r'[\u0D80-\u0DFF]', str(fields)))
            )
            result["status"] = "pass" if has_sinhala else "fail"
            result["message"] = "Sinhala text detected" if has_sinhala else "No Sinhala text found"
            return result

        if key == "tamil_language":
            has_tamil = (
                "tamil" in languages
                or bool(fields.get("tamil_text"))
                or bool(re.search(r'[\u0B80-\u0BFF]', str(fields)))
            )
            result["status"] = "pass" if has_tamil else "fail"
            result["message"] = "Tamil text detected" if has_tamil else "No Tamil text found"
            return result

        if key == "english_language":
            has_english = "english" in languages
            result["status"] = "pass" if has_english else "fail"
            result["message"] = "English text detected" if has_english else "No English text found"
            return result

        # Nutrition facts special handling
        if key == "nutrition_facts":
            nutrition = fields.get("nutrition_facts")
            if nutrition and isinstance(nutrition, dict):
                has_key_nutrients = any(
                    k in nutrition for k in ["energy", "protein", "fat", "carbohydrates"]
                )
                if has_key_nutrients:
                    result["status"] = "pass"
                    result["found_value"] = f"Found: {', '.join(k for k in nutrition if not k.startswith('_'))}"
                elif nutrition.get("_has_nutrition_section"):
                    result["status"] = "warning"
                    result["message"] = "Nutrition section detected but key nutrients not fully extracted"
                else:
                    result["status"] = "fail"
            else:
                result["status"] = "fail"
                result["message"] = "No nutrition information panel found"
            return result

        # Standard field check
        value = fields.get(key)
        if value and str(value).strip():
            result["status"] = "pass"
            result["found_value"] = str(value)[:100]
        else:
            severity = rule.get("severity", "error")
            result["status"] = "fail" if severity == "error" else "warning"
            result["message"] = f"{rule['rule_name']} not found on label"

        return result
