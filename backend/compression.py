from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
import re
from typing import BinaryIO

from PIL import Image
from pypdf import PdfWriter


SUPPORTED_TYPES = ("png", "jpg", "jpeg", "pdf", "txt")


@dataclass
class CompressionOutput:
	data: bytes
	filename: str
	mime_type: str
	file_type: str


def _quality_for_level(compression_level: int) -> int:
	if compression_level <= 2:
		return 85
	if compression_level <= 5:
		return 70
	if compression_level <= 7:
		return 55
	return 40


def _rewind(file_obj: BinaryIO) -> BinaryIO:
	if hasattr(file_obj, "seek"):
		file_obj.seek(0)
	return file_obj


def _text_cleanup(content: str) -> str:
	lines = []
	previous_blank = False

	for raw_line in content.splitlines():
		line = raw_line.rstrip()
		if line:
			lines.append(line)
			previous_blank = False
		elif not previous_blank:
			lines.append("")
			previous_blank = True

	cleaned = "\n".join(lines).strip()
	return re.sub(r"[ \t]+\n", "\n", cleaned)


def compress_pdf(file_obj: BinaryIO, compression_level: int) -> bytes:
	file_obj = _rewind(file_obj)
	writer = PdfWriter(clone_from=file_obj)

	for page in writer.pages:
		page.compress_content_streams()

	if compression_level >= 2:
		writer.compress_identical_objects(
			remove_duplicates=True,
			remove_unreferenced=compression_level >= 3,
		)

	output_buffer = BytesIO()
	writer.write(output_buffer)
	return output_buffer.getvalue()


def compress_image(file_obj: BinaryIO, compression_level: int, file_type: str) -> bytes:
	file_obj = _rewind(file_obj)
	image = Image.open(file_obj)
	quality = _quality_for_level(compression_level)
	output_buffer = BytesIO()
	extension = file_type.lower()

	if extension in {"jpg", "jpeg"}:
		image = image.convert("RGB")
		image.save(output_buffer, format="JPEG", quality=quality, optimize=True, progressive=True)
	else:
		if image.mode not in {"RGB", "RGBA"}:
			image = image.convert("RGBA" if "A" in image.getbands() else "RGB")
		image.save(output_buffer, format="PNG", optimize=True, compress_level=min(9, max(1, compression_level)))

	return output_buffer.getvalue()


def compress_text(file_obj: BinaryIO) -> bytes:
	file_obj = _rewind(file_obj)
	content = file_obj.read().decode("utf-8", errors="ignore")
	cleaned = _text_cleanup(content)
	return cleaned.encode("utf-8")


def compress_uploaded_file(file_obj: BinaryIO, compression_level: int) -> CompressionOutput:
	filename = getattr(file_obj, "name", "compressed_file")
	file_type = filename.rsplit(".", 1)[-1].lower() if "." in filename else "txt"

	if file_type == "pdf":
		compressed_data = compress_pdf(file_obj, compression_level)
		mime_type = "application/pdf"
		output_name = f"compressed_{filename}"
	elif file_type in {"png", "jpg", "jpeg"}:
		compressed_data = compress_image(file_obj, compression_level, file_type)
		mime_type = "image/png" if file_type == "png" else "image/jpeg"
		output_name = f"compressed_{filename}"
	elif file_type == "txt":
		compressed_data = compress_text(file_obj)
		mime_type = "text/plain"
		output_name = f"compressed_{filename}"
	else:
		raise ValueError(f"Unsupported file type: {file_type}")

	return CompressionOutput(
		data=compressed_data,
		filename=output_name,
		mime_type=mime_type,
		file_type=file_type,
	)