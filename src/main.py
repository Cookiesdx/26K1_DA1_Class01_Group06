import argparse
import sys
import threading
import time
from pathlib import Path

_LOADING_MESSAGE = "Loading, not stuck, please wait..."
_LOADING_INTERVAL = 1.0


class _LoadingTimer:
    def __init__(self, stream=sys.stderr, message=_LOADING_MESSAGE):
        self.stream = stream
        self.message = message
        self._stop_event = threading.Event()
        self._thread = None
        self._last_len = 0
        self._interactive = stream.isatty()

    def start(self):
        if not self._interactive:
            print(self.message, file=self.stream, flush=True)
            return
        self._write_line(0)
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def _write_line(self, elapsed):
        line = f"{self.message} {elapsed}s"
        self._last_len = max(self._last_len, len(line))
        self.stream.write("\r" + line.ljust(self._last_len))
        self.stream.flush()

    def _run(self):
        started = time.monotonic()
        while not self._stop_event.wait(_LOADING_INTERVAL):
            self._write_line(int(time.monotonic() - started))

    def stop(self):
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join()
        if self._interactive:
            self.stream.write("\r" + " " * self._last_len + "\r")
            self.stream.flush()


_loading_timer = None
if __name__ == "__main__":
    _loading_timer = _LoadingTimer()
    _loading_timer.start()

from vnexpress import download_specific
from mmr import extract_with_mmr
from textrank import extract_with_textrank
from transform import (
    DEFAULT_MAX_CHUNK_LENGTH,
    load_news_dataset,
    prepare_document,
    split_title,
)

if _loading_timer is not None:
    _loading_timer.stop()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Summarize Vietnamese news articles with TextRank and MMR."
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=None,
        help="a .txt file or a directory to sweep recursively",
    )
    parser.add_argument(
        "--url",
        default=None,
        help="download article text from a URL instead of a path",
    )
    parser.add_argument(
        "--method",
        choices=("textrank", "mmr", "both"),
        default="both",
        help="summarizer to run (default: both)",
    )
    parser.add_argument("--top-n", type=int, default=3, help="chunks per summary")
    parser.add_argument(
        "--chunk-length",
        type=int,
        default=DEFAULT_MAX_CHUNK_LENGTH,
        help="maximum characters per chunk",
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=0.1,
        help="TextRank similarity edge threshold",
    )
    parser.add_argument(
        "--diversity",
        type=float,
        default=0.5,
        help="MMR diversity weight",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="process only the first N records",
    )
    return parser


def _format_summary(selected: list[str]) -> str:
    return " ".join(selected).replace("_", " ")


def _resolve_path(value: str | Path, base_dir: Path | None = None) -> Path | None:
    try:
        candidate = Path(
            value.strip() if isinstance(value, str) else value
        ).expanduser()
    except (TypeError, ValueError):
        return None
    if base_dir is not None and not candidate.is_absolute():
        candidate = base_dir / candidate
    try:
        return candidate if candidate.is_file() else None
    except (OSError, ValueError):
        return None


def main(argv: list[str] | None = None) -> int:
    raw_argv = sys.argv[1:] if argv is None else argv
    parser = build_parser()
    if not raw_argv:
        parser.print_help()
        return 0
    args = parser.parse_args(argv)

    if args.url and args.path:
        parser.error("provide either a PATH or --url, not both")
    if not args.url and not args.path:
        parser.print_help()
        return 0

    if args.url:
        base_dir = Path.cwd()
        result = download_specific(args.url)
        resolved = _resolve_path(result, base_dir)
        if resolved is not None:
            records = load_news_dataset(resolved)
        else:
            title, body = split_title(result)
            records = [
                {
                    "category": "",
                    "path": args.url,
                    "title": title,
                    "text": body,
                }
            ]
    else:
        records = load_news_dataset(args.path)

    if not records:
        source = args.url if args.url else args.path
        print(f"No .txt files found under {source}", file=sys.stderr)
        return 1

    if args.limit is not None:
        records = records[: args.limit]

    total = len(records)
    for index, record in enumerate(records, start=1):
        doc = prepare_document(record["text"], max_chunk_length=args.chunk_length)
        if not doc["chunks"]:
            print(f"[skip] {record['path']} (no usable sentences)", file=sys.stderr)
            continue

        header = f"[{index}/{total}]"
        if record["category"]:
            header += f" category: {record['category']}"
        print(header)
        print(f"file: {record['path']}")
        if record["title"]:
            print(f"title: {record['title']}")

        if args.method in ("textrank", "both"):
            selected = extract_with_textrank(
                doc["chunk_embeddings"],
                doc["chunks"],
                top_n=args.top_n,
                threshold=args.threshold,
            )
            print("--- TextRank ---")
            print(_format_summary(selected))

        if args.method in ("mmr", "both"):
            selected = extract_with_mmr(
                doc["doc_embedding"],
                doc["chunk_embeddings"],
                doc["chunks"],
                top_n=args.top_n,
                diversity=args.diversity,
            )
            print("--- MMR ---")
            print(_format_summary(selected))

        print()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
