from __future__ import annotations

from io import BytesIO
import unittest

from PIL import Image
from pypdf import PdfWriter

from backend.compression import compress_uploaded_file


class CompressionTests(unittest.TestCase):
	def _build_pdf(self) -> BytesIO:
		buffer = BytesIO()
		writer = PdfWriter()
		writer.add_blank_page(width=72, height=72)
		writer.write(buffer)
		buffer.seek(0)
		buffer.name = "sample.pdf"
		return buffer

	def _build_png(self) -> BytesIO:
		buffer = BytesIO()
		image = Image.new("RGB", (20, 20), color="blue")
		image.save(buffer, format="PNG")
		buffer.seek(0)
		buffer.name = "sample.png"
		return buffer

	def _build_text(self) -> BytesIO:
		buffer = BytesIO(b"Hello   world\n\nThis   is   CloudCompress   \n")
		buffer.name = "sample.txt"
		return buffer

	def test_compress_pdf(self) -> None:
		result = compress_uploaded_file(self._build_pdf(), 5)

		self.assertEqual(result.file_type, "pdf")
		self.assertEqual(result.mime_type, "application/pdf")
		self.assertTrue(result.data.startswith(b"%PDF"))

	def test_compress_png(self) -> None:
		result = compress_uploaded_file(self._build_png(), 5)

		self.assertEqual(result.file_type, "png")
		self.assertEqual(result.mime_type, "image/png")
		self.assertTrue(result.data.startswith(b"\x89PNG"))

	def test_compress_text(self) -> None:
		result = compress_uploaded_file(self._build_text(), 5)

		self.assertEqual(result.file_type, "txt")
		self.assertEqual(result.mime_type, "text/plain")
		self.assertEqual(result.data, b"Hello   world\n\nThis   is   CloudCompress")

	def test_unsupported_extension_raises(self) -> None:
		buffer = BytesIO(b"data")
		buffer.name = "sample.zip"

		with self.assertRaises(ValueError):
			compress_uploaded_file(buffer, 5)


if __name__ == "__main__":
	unittest.main()