from __future__ import annotations

from dataclasses import dataclass
import re
from pathlib import Path

from pypdf import PdfReader


@dataclass(frozen=True)
class Chunk:
    id: str
    page_start: int
    page_end: int
    heading: str
    text: str


HEADING_PATTERN = re.compile(
    r"^(?:\d{1,2}(?:\.\d+)?\.|[A-Z]\.\d+|SCHEDULE\s+[A-Z]|RECITALS|IN WITNESS WHEREOF)\s+.+$",
    re.MULTILINE,
)


def extract_pages(pdf_path: Path) -> list[tuple[int, str]]:
    reader = PdfReader(str(pdf_path))
    pages: list[tuple[int, str]] = []
    for index, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        pages.append((index, normalize_text(text)))
    return pages


def normalize_text(text: str) -> str:
    text = text.replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def chunk_document(pages: list[tuple[int, str]]) -> list[Chunk]:
    chunks: list[Chunk] = []
    active_heading = "Document opening"
    active_text: list[str] = []
    active_start = pages[0][0] if pages else 1

    def flush(end_page: int) -> None:
        nonlocal active_text, active_start, active_heading
        text = "\n".join(part for part in active_text if part).strip()
        if text:
            chunks.append(
                Chunk(
                    id=f"chunk-{len(chunks) + 1:03d}",
                    page_start=active_start,
                    page_end=end_page,
                    heading=active_heading,
                    text=text,
                )
            )
        active_text = []

    for page_no, page_text in pages:
        split_points = list(HEADING_PATTERN.finditer(page_text))
        if not split_points:
            active_text.append(f"[page {page_no}]\n{page_text}")
            continue

        cursor = 0
        for match in split_points:
            before = page_text[cursor : match.start()].strip()
            if before:
                active_text.append(f"[page {page_no}]\n{before}")
            flush(page_no)
            active_heading = match.group(0).strip()
            active_start = page_no
            cursor = match.end()
        rest = page_text[cursor:].strip()
        if rest:
            active_text.append(f"[page {page_no}]\n{active_heading}\n{rest}")

    if pages:
        flush(pages[-1][0])
    return merge_short_table_chunks(chunks)


def merge_short_table_chunks(chunks: list[Chunk]) -> list[Chunk]:
    merged: list[Chunk] = []
    for chunk in chunks:
        is_table_continuation = (
            chunk.heading.startswith(("A.2", "B.1"))
            or "Milest" in chunk.text
            or "Installm" in chunk.text
            or "Severity Definition" in chunk.text
        )
        if merged and is_table_continuation and len(chunk.text) < 1500:
            previous = merged.pop()
            merged.append(
                Chunk(
                    id=previous.id,
                    page_start=previous.page_start,
                    page_end=max(previous.page_end, chunk.page_end),
                    heading=previous.heading,
                    text=f"{previous.text}\n\n{chunk.text}",
                )
            )
        else:
            merged.append(chunk)
    return [
        Chunk(
            id=f"chunk-{index:03d}",
            page_start=chunk.page_start,
            page_end=chunk.page_end,
            heading=chunk.heading,
            text=chunk.text,
        )
        for index, chunk in enumerate(merged, start=1)
    ]
