"""API integration tests using FastAPI's TestClient (no live server needed).

Run with:
    python -m pytest tests/test_api.py -v
"""
from __future__ import annotations

import base64
from io import BytesIO
import unittest

from fastapi.testclient import TestClient
from PIL import Image
from pypdf import PdfWriter

from backend.api import app

client = TestClient(app)


def _pdf_bytes() -> bytes:
    buf = BytesIO()
    w = PdfWriter()
    w.add_blank_page(width=72, height=72)
    w.write(buf)
    return buf.getvalue()


def _png_bytes() -> bytes:
    buf = BytesIO()
    Image.new("RGB", (20, 20), color="red").save(buf, format="PNG")
    return buf.getvalue()


def _txt_bytes() -> bytes:
    return b"Hello   world\n\nThis is CloudCompress   \n"


class HealthTests(unittest.TestCase):
    def test_health_ok(self) -> None:
        r = client.get("/health")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {"status": "ok"})


class SupportedTypesTests(unittest.TestCase):
    def test_returns_list(self) -> None:
        r = client.get("/supported-types")
        self.assertEqual(r.status_code, 200)
        types = r.json()["types"]
        self.assertIn("pdf", types)
        self.assertIn("png", types)


class CompressEndpointTests(unittest.TestCase):
    def _post(self, filename: str, data: bytes, level: int = 5):
        return client.post(
            "/compress",
            files={"file": (filename, data, "application/octet-stream")},
            data={"compression_level": str(level)},
        )

    def test_compress_pdf(self) -> None:
        r = self._post("sample.pdf", _pdf_bytes())
        self.assertEqual(r.status_code, 200)
        payload = r.json()
        self.assertEqual(payload["file_type"], "pdf")
        self.assertEqual(payload["mime_type"], "application/pdf")
        raw = base64.b64decode(payload["data"])
        self.assertTrue(raw.startswith(b"%PDF"))

    def test_compress_png(self) -> None:
        r = self._post("sample.png", _png_bytes())
        self.assertEqual(r.status_code, 200)
        payload = r.json()
        self.assertEqual(payload["file_type"], "png")
        raw = base64.b64decode(payload["data"])
        self.assertTrue(raw.startswith(b"\x89PNG"))

    def test_compress_txt(self) -> None:
        r = self._post("sample.txt", _txt_bytes())
        self.assertEqual(r.status_code, 200)
        payload = r.json()
        self.assertEqual(payload["file_type"], "txt")
        self.assertIn("original_size", payload)
        self.assertIn("reduction_percent", payload)

    def test_unsupported_type_returns_415(self) -> None:
        r = self._post("archive.zip", b"fake zip data")
        self.assertEqual(r.status_code, 415)

    def test_invalid_level_returns_422(self) -> None:
        r = self._post("sample.txt", _txt_bytes(), level=99)
        self.assertEqual(r.status_code, 422)

    def test_response_has_all_fields(self) -> None:
        r = self._post("sample.pdf", _pdf_bytes())
        payload = r.json()
        for key in ("filename", "mime_type", "file_type", "original_size",
                    "compressed_size", "reduction_percent", "data"):
            self.assertIn(key, payload, f"Missing field: {key}")


if __name__ == "__main__":
    unittest.main()
