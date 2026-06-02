"""
Tests for Food Label Compliance System
Run with: pytest tests/ -v
"""
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ── Validation Engine Tests ──────────────────────────────────────────────────

class TestValidationEngine:
    def setup_method(self):
        from app.services.validation.validation_service import ValidationEngine
        self.engine = ValidationEngine()

    def test_full_compliant_label(self):
        fields = {
            "product_name": "Spicy Mango Pickle",
            "ingredients": "Mango, Salt, Chilli, Vinegar, Spices",
            "expiry_date": "31/12/2025",
            "manufacturing_date": "01/06/2025",
            "net_weight": "500g",
            "barcode": "9789556180084",
            "manufacturer_name": "Ceylon Foods Ltd",
            "manufacturer_address": "No. 45 Factory Road, Colombo 10, Sri Lanka",
            "nutrition_facts": {"energy": "120", "protein": "2", "fat": "5", "carbohydrates": "18"},
            "batch_number": "A20251001",
            "warnings": "Contains: Chilli. May be hot.",
            "storage_instructions": "Store in a cool, dry place",
            "sinhala_text": "ඇඹුල් ඇඹරිල්ලා",
            "tamil_text": "மாங்காய் ஊறுகாய்",
        }
        result = self.engine.validate(fields, ["english", "sinhala", "tamil"])
        assert result["overall_status"] in ("PASS", "WARNING")
        assert result["compliance_score"] >= 80

    def test_empty_label_fails(self):
        result = self.engine.validate({}, [])
        assert result["overall_status"] == "FAIL"
        assert result["compliance_score"] < 50
        assert len(result["missing_fields"]) > 0

    def test_missing_sinhala_fails(self):
        fields = {
            "product_name": "Test Product",
            "ingredients": "Sugar, Water",
            "expiry_date": "01/01/2026",
            "manufacturing_date": "01/01/2025",
            "net_weight": "200g",
            "manufacturer_name": "Test Co",
            "manufacturer_address": "Colombo, Sri Lanka",
        }
        result = self.engine.validate(fields, ["english"])
        # Sinhala and Tamil should fail
        sinhala_rule = next((r for r in result["checklist_results"] if r["rule_key"] == "sinhala_language"), None)
        assert sinhala_rule is not None
        assert sinhala_rule["status"] == "fail"

    def test_compliance_score_range(self):
        fields = {"product_name": "Test", "ingredients": "Sugar"}
        result = self.engine.validate(fields, ["english"])
        assert 0 <= result["compliance_score"] <= 100

    def test_suggestions_generated(self):
        result = self.engine.validate({}, [])
        assert len(result["suggestions"]) > 0


# ── OCR Field Extractor Tests ─────────────────────────────────────────────────

class TestFieldExtractor:
    def setup_method(self):
        from app.services.ocr.ocr_service import FieldExtractor
        self.extractor = FieldExtractor()

    def test_extract_expiry_date(self):
        text = "Best Before: 31/12/2025"
        fields = self.extractor.extract_all(text)
        assert fields["expiry_date"] is not None
        assert "2025" in fields["expiry_date"]

    def test_extract_net_weight(self):
        text = "Net Weight: 500g\nIngredients: Sugar"
        fields = self.extractor.extract_all(text)
        assert fields["net_weight"] is not None
        assert "500" in fields["net_weight"]

    def test_extract_barcode(self):
        text = "Product Code: 9789556180084"
        fields = self.extractor.extract_all(text)
        assert fields["barcode"] is not None

    def test_extract_manufacturer(self):
        text = "Manufactured by Ceylon Foods Ltd, No 45 Factory Road, Colombo Sri Lanka"
        fields = self.extractor.extract_all(text)
        assert fields["manufacturer_name"] is not None

    def test_detect_sinhala(self):
        text = "Product Name\nනිෂ්පාදනයේ නම"
        fields = self.extractor.extract_all(text)
        assert fields["sinhala_text"] is not None

    def test_detect_tamil(self):
        text = "Product\nதயாரிப்பு பெயர்"
        fields = self.extractor.extract_all(text)
        assert fields["tamil_text"] is not None

    def test_extract_batch_number(self):
        text = "Batch No: A20251001\nExpiry: 01/01/2026"
        fields = self.extractor.extract_all(text)
        assert fields["batch_number"] is not None

    def test_extract_nutrition_facts(self):
        text = "Nutrition Information\nEnergy: 250 kcal\nProtein: 5g\nFat: 10g\nCarbohydrates: 35g"
        fields = self.extractor.extract_all(text)
        assert fields["nutrition_facts"] is not None
        assert "energy" in fields["nutrition_facts"]


# ── Auth Security Tests ───────────────────────────────────────────────────────

class TestSecurity:
    def test_password_hashing(self):
        from app.core.security import get_password_hash, verify_password
        hashed = get_password_hash("testpassword")
        assert hashed != "testpassword"
        assert verify_password("testpassword", hashed)
        assert not verify_password("wrongpassword", hashed)

    def test_jwt_token_creation(self):
        from app.core.security import create_access_token, decode_token
        token = create_access_token({"sub": "123"})
        assert token is not None
        payload = decode_token(token)
        assert payload["sub"] == "123"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
