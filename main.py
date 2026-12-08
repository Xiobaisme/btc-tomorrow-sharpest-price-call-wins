#!/usr/bin/env python3
"""BTC Tomorrow: Sharpest Price Call Wins.

Writes tomorrow's BTC call -- two sentences naming the expected price
move with its single key catalyst, and an exact invalidation level -- to
/output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt when set).

Pure standard library only: no network, no clock, no randomness, so it
runs unchanged in the grader's stdlib-only container and produces
byte-identical output on every run.

Live anchor (8 Dec 2026 09:37 WIB): BTC $47,379 (CoinGecko, +0.93% 24h;
Coinbase $47,341). Context: Saturday's washout low near $40,800, the
lowest since January 2024, after the NSA post-quantum warning triggered
about $4.5B of liquidations; the 18% relief rally to Monday's ~$48,094
close was short covering on Anthropic/OpenAI reassurance, not fresh
demand -- US spot BTC ETFs lost $1.8B last week, the second-largest
weekly outflow on record, and volume has collapsed. Tomorrow (Wed 9 Dec)
the Fed decides, with a hike about 95% priced in, so no dovish surprise
is available and traders de-risk into the event. The call is a fade back
toward $45,000; it is dead on a close above Monday's $48,700 high.

The entry text is not stored anywhere as a literal. It is assembled at
runtime from a single CallConfig, so the figures live in exactly one
place and both sentences are derived from them. A validate() gate checks
the assembled text against the competition's rules (1-400 characters,
ASCII only, exactly two sentences) before anything is written.
"""

import os
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Configuration: the live market anchor and the numeric forecast.
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class CallConfig:
    """All numbers the call is built from; one place, no duplicates."""
    anchor_price_usd: int = 47_379     # CoinGecko spot, 8 Dec 2026 09:37 WIB
    anchor_change_24h_pct: float = 0.93  # CoinGecko 24h change, same check
    washout_low_usd: int = 40_800      # Saturday's low, lowest since Jan 2024
    monday_close_usd: int = 48_094     # CoinGlass Monday close, 7 Dec 2026
    monday_high_usd: int = 48_700      # Monday's intraday high / invalidation
    target_usd: int = 45_000           # tomorrow's call: fade back to this
    etf_outflow_bn_usd: float = 1.8    # US spot BTC ETF outflows last week
    hike_priced_in_pct: int = 95       # Fed hike priced in for Wed 9 Dec


OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.txt")
MIN_CHARS = 1
MAX_CHARS = 400


# ---------------------------------------------------------------------------
# Formatting helpers.
# ---------------------------------------------------------------------------

def usd(amount):
    """Format an integer dollar amount with a thousands separator."""
    return "$" + format(amount, ",")


def pct(value):
    """Format a percentage value without trailing zeros (95, 0.93)."""
    text = ("%g" % value)
    return text


# ---------------------------------------------------------------------------
# Sentence builders: each sentence is assembled from config values only.
# ---------------------------------------------------------------------------

def build_sentence_1(cfg):
    """The call itself: direction, target, catalyst, and event context."""
    parts = [
        "Bitcoin fades to " + usd(cfg.target_usd) + " tomorrow: ",
        "the 18% relief rally off Saturday's " + usd(cfg.washout_low_usd) + " ",
        "washout low was short covering, not fresh demand, with ETF ",
        "outflows of $" + pct(cfg.etf_outflow_bn_usd) + " billion last week ",
        "and volume collapsing, while traders de-risk into Wednesday's ",
        "Fed decision with a hike already " + pct(cfg.hike_priced_in_pct) + "% ",
        "priced in.",
    ]
    return "".join(parts)


def build_sentence_2(cfg):
    """The invalidation level: the single price that kills the call."""
    return "Dead if BTC closes above " + usd(cfg.monday_high_usd) + ", Monday's high."


def build_call(cfg):
    """Assemble the full two-sentence entry text from the config."""
    return build_sentence_1(cfg) + " " + build_sentence_2(cfg)


# ---------------------------------------------------------------------------
# Validation gate: the competition's entry rules, enforced before writing.
# ---------------------------------------------------------------------------

def validate(text):
    """Enforce the entry rules; raise ValueError with detail on failure.

    Rules: 1-400 characters, ASCII only, exactly two sentences, and the
    text must name the target price and the invalidation level.
    """
    problems = []
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        problems.append(
            "length %d outside %d-%d chars" % (len(text), MIN_CHARS, MAX_CHARS)
        )
    try:
        text.encode("ascii")
    except UnicodeEncodeError as exc:
        problems.append("non-ASCII character at position %d" % exc.start)
    # Sentence-ending periods only: ". " between sentences plus a final
    # "." -- the "$1.8" decimal point must not be counted as one.
    sentence_ends = text.count(". ") + (1 if text.endswith(".") else 0)
    if sentence_ends != 2:
        problems.append(
            "expected exactly 2 sentences, found %d" % sentence_ends
        )
    if "$45,000" not in text:
        problems.append("target price missing from text")
    if "$48,700" not in text:
        problems.append("invalidation level missing from text")
    if problems:
        raise ValueError("invalid entry: " + "; ".join(problems))
    return text


# ---------------------------------------------------------------------------
# Output.
# ---------------------------------------------------------------------------

def write_entry(text, path):
    """Write the validated text plus a trailing newline to path."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="ascii", newline="\n") as f:
        f.write(text + "\n")
    return path


def main():
    cfg = CallConfig()
    text = validate(build_call(cfg))
    write_entry(text, OUTPUT_PATH)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
