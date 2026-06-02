"""
OCR Service - Handles image preprocessing and text extraction
Supports EasyOCR, Tesseract, and PDF text extraction
"""
import os
import re
import time
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

import cv2
import numpy as np
from PIL import Image
import pdfplumber

logger = logging.getLogger(__name__)


class ImagePreprocessor:
    """OpenCV-based image preprocessing for better OCR accuracy"""

    @staticmethod
    def preprocess(image_path: str) -> np.ndarray:
        img = cv2.imread(image_path)
        if img is None:
            img = np.array(Image.open(image_path))
            img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)

        # Resize if too small
        h, w = img.shape[:2]
        if w < 1000:
            scale = 1000 / w
            img = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)

        # Denoise
        denoised = cv2.fastNlMeansDenoisingColored(img, None, 10, 10, 7, 21)

        # Convert to grayscale
        gray = cv2.cvtColor(denoised, cv2.COLOR_BGR2GRAY)

        # Adaptive threshold for better text extraction
        thresh = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
        )

        # Deskew
        coords = np.column_stack(np.where(thresh > 0))
        if len(coords) > 0:
            angle = cv2.minAreaRect(coords)[-1]
            if angle < -45:
                angle = -(90 + angle)
            else:
                angle = -angle
            if abs(angle) < 10:
                (h, w) = thresh.shape[:2]
                center = (w // 2, h // 2)
                M = cv2.getRotationMatrix2D(center, angle, 1.0)
                thresh = cv2.warpAffine(
                    thresh, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE
                )

        return thresh

    @staticmethod
    def detect_regions(image_path: str) -> Dict[str, Any]:
        """Detect label regions (nutrition table, ingredients, etc.)"""
        img = cv2.imread(image_path)
        if img is None:
            return {}

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        h, w = gray.shape

        # Simple region detection based on text density
        regions = {
            "top_region": {"y": 0, "height": h // 3, "likely": "product_name"},
            "middle_region": {"y": h // 3, "height": h // 3, "likely": "ingredients"},
            "bottom_region": {"y": 2 * h // 3, "height": h // 3, "likely": "nutrition"},
        }
        return regions


class OCREngine:
    """Multi-engine OCR with EasyOCR primary, Tesseract fallback"""

    _easyocr_reader = None

    @classmethod
    def get_easyocr_reader(cls):
        if cls._easyocr_reader is None:
            try:
                import easyocr
                cls._easyocr_reader = easyocr.Reader(
                    ["en", "si", "ta"],  # English, Sinhala, Tamil
                    gpu=False,
                    verbose=False,
                )
                logger.info("EasyOCR initialized with en/si/ta")
            except Exception as e:
                logger.warning(f"EasyOCR init failed: {e}")
        return cls._easyocr_reader

    def extract_with_easyocr(self, image_path: str) -> Tuple[str, float, List[str]]:
        reader = self.get_easyocr_reader()
        if not reader:
            return "", 0.0, []

        try:
            results = reader.readtext(image_path, detail=1, paragraph=False)
            texts = []
            confidences = []
            for bbox, text, conf in results:
                if text.strip():
                    texts.append(text)
                    confidences.append(conf)

            full_text = "\n".join(texts)
            avg_conf = sum(confidences) / len(confidences) if confidences else 0.0

            # Detect languages
            languages = self._detect_languages(full_text)
            return full_text, avg_conf, languages
        except Exception as e:
            logger.error(f"EasyOCR extraction error: {e}")
            return "", 0.0, []

    def extract_with_tesseract(self, image_path: str) -> Tuple[str, float, List[str]]:
        try:
            import pytesseract
            # Try multiple languages
            configs = [
                "--oem 3 --psm 6 -l eng+sin+tam",
                "--oem 3 --psm 6 -l eng",
            ]
            text = ""
            for config in configs:
                try:
                    text = pytesseract.image_to_string(Image.open(image_path), config=config)
                    if text.strip():
                        break
                except Exception:
                    continue

            confidence = 0.7 if text.strip() else 0.0
            languages = self._detect_languages(text)
            return text, confidence, languages
        except Exception as e:
            logger.error(f"Tesseract error: {e}")
            return "", 0.0, []

    def _detect_languages(self, text: str) -> List[str]:
        """Detect languages present in text"""
        languages = []
        if text:
            # English: Latin characters
            if re.search(r'[a-zA-Z]{3,}', text):
                languages.append("english")
            # Sinhala unicode range: 0D80–0DFF
            if re.search(r'[\u0D80-\u0DFF]', text):
                languages.append("sinhala")
            # Tamil unicode range: 0B80–0BFF
            if re.search(r'[\u0B80-\u0BFF]', text):
                languages.append("tamil")
        return languages


class FieldExtractor:
    """Extract structured fields from raw OCR text"""

    def extract_all(self, raw_text: str) -> Dict[str, Any]:
        return {
            "product_name": self._extract_product_name(raw_text),
            "ingredients": self._extract_ingredients(raw_text),
            "expiry_date": self._extract_expiry_date(raw_text),
            "manufacturing_date": self._extract_manufacturing_date(raw_text),
            "net_weight": self._extract_net_weight(raw_text),
            "barcode": self._extract_barcode(raw_text),
            "manufacturer_name": self._extract_manufacturer_name(raw_text),
            "manufacturer_address": self._extract_manufacturer_address(raw_text),
            "nutrition_facts": self._extract_nutrition_facts(raw_text),
            "batch_number": self._extract_batch_number(raw_text),
            "warnings": self._extract_warnings(raw_text),
            "storage_instructions": self._extract_storage(raw_text),
            "sinhala_text": self._extract_sinhala(raw_text),
            "tamil_text": self._extract_tamil(raw_text),
        }

    def _extract_product_name(self, text: str) -> Optional[str]:
        # Usually the largest/first prominent text
        lines = [l.strip() for l in text.split('\n') if l.strip()]
        if lines:
            return lines[0][:200]
        return None

    def _extract_ingredients(self, text: str) -> Optional[str]:
        patterns = [
            r'(?i)ingredients?\s*:?\s*(.{20,500}?)(?:\n\n|\Z|net weight|nutrition)',
            r'(?i)contains\s*:?\s*(.{20,300}?)(?:\n\n|\Z)',
            r'(?i)ingredient list\s*:?\s*(.{20,500}?)(?:\n\n|\Z)',
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.DOTALL)
            if match:
                return match.group(1).strip()[:500]
        return None

    def _extract_expiry_date(self, text: str) -> Optional[str]:
        patterns = [
            r'(?i)(?:best before|expiry date?|exp\.?|use by|bb)\s*[:\-]?\s*(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4})',
            r'(?i)(?:best before|expiry|exp)\s*[:\-]?\s*(\w+\s+\d{4})',
            r'(?i)(?:best before|expiry)\s*[:\-]?\s*(\d{4}[\/\-\.]\d{1,2}[\/\-\.]\d{1,2})',
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        return None

    def _extract_manufacturing_date(self, text: str) -> Optional[str]:
        patterns = [
            r'(?i)(?:mfg\.?|manufactured|manufacturing|mfd\.?|production)\s*(?:date)?\s*[:\-]?\s*(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4})',
            r'(?i)(?:packed on|date of manufacture)\s*[:\-]?\s*(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4})',
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        return None

    def _extract_net_weight(self, text: str) -> Optional[str]:
        patterns = [
            r'(?i)(?:net weight|net wt\.?|nett weight|weight)\s*[:\-]?\s*(\d+\.?\d*\s*(?:g|kg|ml|l|oz|lb))',
            r'(\d+\.?\d*\s*(?:grams?|kilograms?|millilitres?|litres?))',
            r'(?i)(?:contents|net)\s*[:\-]?\s*(\d+\.?\d*\s*(?:g|kg|ml|l))',
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None

    def _extract_barcode(self, text: str) -> Optional[str]:
        # EAN-13, EAN-8, UPC
        patterns = [
            r'\b(\d{13})\b',
            r'\b(\d{12})\b',
            r'\b(\d{8})\b',
            r'(?i)barcode\s*[:\-]?\s*(\d{8,13})',
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        return None

    def _extract_manufacturer_name(self, text: str) -> Optional[str]:
        patterns = [
            r'(?i)(?:manufactured|produced|distributed|marketed)\s+by\s*[:\-]?\s*([A-Z][^\n,\.]{5,100})',
            r'(?i)(?:manufacturer|producer)\s*[:\-]?\s*([A-Z][^\n]{5,100})',
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()[:200]
        return None

    def _extract_manufacturer_address(self, text: str) -> Optional[str]:
        patterns = [
            r'(?i)(?:manufactured|produced|distributed)\s+by[:\-]?\s*[A-Za-z\s]+[,\.]?\s*([^\n]{20,300}(?:road|street|lane|avenue|blvd|place|drive|rd|st|ln|ave)[^\n]{0,100})',
            r'(?i)(?:address|factory|plant)\s*[:\-]?\s*([A-Z][^\n]{20,300})',
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()[:300]
        return None

    def _extract_nutrition_facts(self, text: str) -> Optional[Dict]:
        nutrition = {}
        patterns = {
            "energy": r'(?i)energy\s*[:\|]?\s*(\d+\.?\d*)\s*(?:kcal|kj|cal)',
            "protein": r'(?i)protein\s*[:\|]?\s*(\d+\.?\d*)\s*g',
            "fat": r'(?i)(?:total\s+)?fat\s*[:\|]?\s*(\d+\.?\d*)\s*g',
            "carbohydrates": r'(?i)(?:total\s+)?carbohydrates?\s*[:\|]?\s*(\d+\.?\d*)\s*g',
            "sugar": r'(?i)(?:of which\s+)?sugar\s*[:\|]?\s*(\d+\.?\d*)\s*g',
            "sodium": r'(?i)sodium\s*[:\|]?\s*(\d+\.?\d*)\s*(?:mg|g)',
            "fiber": r'(?i)(?:dietary\s+)?(?:fibre|fiber)\s*[:\|]?\s*(\d+\.?\d*)\s*g',
        }
        has_nutrition_header = bool(re.search(r'(?i)nutrition(al)?\s*(facts?|information|value)', text))

        for key, pattern in patterns.items():
            match = re.search(pattern, text)
            if match:
                nutrition[key] = match.group(1)

        if nutrition or has_nutrition_header:
            nutrition["_has_nutrition_section"] = True
            return nutrition
        return None

    def _extract_batch_number(self, text: str) -> Optional[str]:
        patterns = [
            r'(?i)(?:batch|lot)\s*(?:no\.?|number|#|code)?\s*[:\-]?\s*([A-Z0-9]{3,20})',
            r'(?i)(?:batch|lot)\s*[:\-]?\s*([A-Z0-9\/\-]{3,20})',
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        return None

    def _extract_warnings(self, text: str) -> Optional[str]:
        patterns = [
            r'(?i)(?:warning|caution|allergen|allergy advice|contains)\s*[:\-]?\s*(.{10,300}?)(?:\n\n|\Z)',
            r'(?i)(?:may contain|free from)\s*(.{10,200}?)(?:\n|\Z)',
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.DOTALL)
            if match:
                return match.group(1).strip()[:300]
        return None

    def _extract_storage(self, text: str) -> Optional[str]:
        patterns = [
            r'(?i)(?:storage|store|keep)\s*(?:instructions?|conditions?)?\s*[:\-]?\s*(.{10,200}?)(?:\n\n|\Z)',
            r'(?i)(?:best stored|refrigerate|freeze)\s*(.{10,150}?)(?:\n|\Z)',
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.DOTALL)
            if match:
                return match.group(1).strip()[:200]
        return None

    def _extract_sinhala(self, text: str) -> Optional[str]:
        sinhala_chars = re.findall(r'[\u0D80-\u0DFF\s]+', text)
        result = ' '.join([s.strip() for s in sinhala_chars if len(s.strip()) > 2])
        return result[:500] if result else None

    def _extract_tamil(self, text: str) -> Optional[str]:
        tamil_chars = re.findall(r'[\u0B80-\u0BFF\s]+', text)
        result = ' '.join([s.strip() for s in tamil_chars if len(s.strip()) > 2])
        return result[:500] if result else None


class OCRService:
    """Main OCR service orchestrator"""

    def __init__(self):
        self.preprocessor = ImagePreprocessor()
        self.engine = OCREngine()
        self.extractor = FieldExtractor()

    def process_image(self, file_path: str) -> Dict[str, Any]:
        start_time = time.time()
        result = {
            "raw_text": "",
            "extracted_fields": {},
            "confidence_score": 0.0,
            "languages_detected": [],
            "ocr_engine": "easyocr",
            "processing_time": 0.0,
        }

        try:
            ext = Path(file_path).suffix.lower()

            if ext == ".pdf":
                raw_text, conf = self._process_pdf(file_path)
                result["ocr_engine"] = "pdfplumber"
            else:
                # Try EasyOCR first
                raw_text, conf, langs = self.engine.extract_with_easyocr(file_path)

                # Fallback to Tesseract
                if not raw_text or conf < 0.3:
                    t_text, t_conf, t_langs = self.engine.extract_with_tesseract(file_path)
                    if t_conf > conf:
                        raw_text, conf, langs = t_text, t_conf, t_langs
                        result["ocr_engine"] = "tesseract"

                result["languages_detected"] = langs

            result["raw_text"] = raw_text
            result["confidence_score"] = round(conf, 3)
            result["extracted_fields"] = self.extractor.extract_all(raw_text)

        except Exception as e:
            logger.error(f"OCR processing error: {e}")
            result["error"] = str(e)

        result["processing_time"] = round(time.time() - start_time, 2)
        return result

    def _process_pdf(self, file_path: str) -> Tuple[str, float]:
        try:
            texts = []
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        texts.append(text)
            full_text = "\n\n".join(texts)
            return full_text, 0.95 if full_text else 0.0
        except Exception as e:
            logger.error(f"PDF extraction error: {e}")
            return "", 0.0
