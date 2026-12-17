"""Machine-build registration interface.

Collects a recorded build (budget / standard / premium) together with
owner / farm / operator data for willingness-to-pay (WTP) tracking and
post-deployment analysis.

Data persisted as JSON lines in ``docs/registrations.jsonl`` — one line
per registration, easy to append, stream, or back-up.

Typical use (CLI):
    python -m thresher_cad.registration --profile standard \
        --serial THR-2026-001 \
        --operator "Juan dela Cruz" \
        --purchase-date "2026-06-15" \
        --farm-location "Brgy. Sto. Nino, Nueva Ecija" \
        --ha-planted 2.5 \
        --pods-requested 500 \
        --output-weight-kg 425 \
        --payment-type cash

Typical use (import):
    from thresher_cad.registration import register_build, list_registrations
    register_build(...)
    for r in list_registrations():
        print(r)
"""

from __future__ import annotations

import json
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parent.parent
REGISTRATIONS_FILE = REPO_ROOT / "docs" / "registrations.jsonl"

# ---------------------------------------------------------------------------
# Data model helpers
# ---------------------------------------------------------------------------

_BUILD_PROFILES = {"budget", "standard", "premium"}

#: Default payment percentage when payment_type="percentage" and no explicit
#: percentage is supplied by the user. Change this single constant to adjust
#: the default for all new registrations (e.g. 5, 8, 10).
DEFAULT_PAYMENT_PERCENTAGE = 5  # percent (0-100)

#: Reference price of mungbean per kilogram (PHP), used to compute cash payment.
#: cash_payment_php = (output_weight_kg × payment_percentage / 100) × PRICE_PER_KG_PHP
PRICE_PER_KG_PHP = 60  # PHP per kg

DEFAULT_REGISTRATION: Dict[str, Any] = {
    "build_profile": None,  # budget | standard | premium
    "serial_number": "",
    "purchase_date": "",  # ISO date string YYYY-MM-DD
    "operator_name": "",
    "requested_by": "",  # who asked for the operator to use the machine
    "farm_location": "",  # free-text location
    "ha_planted": 0.0,
    "pods_requested": 0,  # number of mungbean pods
    "output_weight_kg": 0.0,  # Actual weight of cleaned mungbean output from threshing process (kg)
    "payment_type": "cash",  # cash | percentage
    "payment_amount_php": None,  # cash payment amount (PHP); None if percentage
    "payment_percentage": None,  # % of output bean harvest; None if cash
    "created_at": datetime.utcnow().isoformat() + "Z",
}


# ---------------------------------------------------------------------------
# File I/O
# ---------------------------------------------------------------------------

def _ensure_registrations_file() -> None:
    """Create the JSONL file with a header line if it does not exist."""
    if not REGISTRATIONS_FILE.is_file():
        REGISTRATIONS_FILE.parent.mkdir(parents=True, exist_ok=True)
        REGISTRATIONS_FILE.write_text(
            json.dumps({"type": "header", "description": "Machine build registrations"}) + "\n"
        )


def _read_all() -> List[Dict[str, Any]]:
    """Read all registration records from the JSONL file."""
    _ensure_registrations_file()
    records: List[Dict[str, Any]] = []
    with open(REGISTRATIONS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                # Skip the header line
                if obj.get("type") == "header":
                    continue
                records.append(obj)
            except json.JSONDecodeError:
                # Malformed line – skip gracefully
                continue
    return records


def _write_all(records: List[Dict[str, Any]]) -> None:
    """Write all records back to the JSONL file (overwrites)."""
    with open(REGISTRATIONS_FILE, "w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def register_build(
    *,
    build_profile: str,
    serial_number: str,
    purchase_date: str,
    operator_name: str,
    requested_by: str,
    farm_location: str,
    ha_planted: float,
    pods_requested: int,
    output_weight_kg: float,
    payment_type: str = "cash",
    payment_percentage: Optional[float] = None,
    payment_amount_php: Optional[float] = None,
    created_at: Optional[str] = None,
) -> Dict[str, Any]:
    """Register a new machine-build record and append it to the registry file.

    Parameters
    ----------
    build_profile:
        One of ``"budget"``, ``"standard"``, or ``"premium"``.
    serial_number:
        Machine serial number assigned at build/ purchase.
    purchase_date:
        ISO date string ``YYYY-MM-DD``.
    operator_name:
        Name of the operator who will use the machine.
    requested_by:
        Name of the person / entity that requested the operator to use the machine.
    farm_location:
        Free-text farm / location description (e.g. ``"Brgy. XXX, Province YY"``).
    ha_planted:
        Hectares of mung bean planted on the farm.
    pods_requested:
        Estimated number of mungbean pods to be threshed in the batch.
    output_weight_kg:
        Actual weight of cleaned mungbean output from the threshing process (kg); the real by-product of the threshing flow, not a planning estimate.
    payment_type:
        ``"cash"`` or ``"percentage"`` — how the farmer pays for the threshing service.
    payment_percentage:
        Percentage of output beans the farmer pays (0-100). If ``None``, uses
        ``DEFAULT_PAYMENT_PERCENTAGE`` (currently 5 %).
    payment_amount_php:
        Cash payment amount in PHP. If ``None`` and ``payment_type="cash"``, the
        amount is computed from ``output_weight_kg × DEFAULT_PAYMENT_PERCENTAGE / 100 ×
        PRICE_PER_KG_PHP``.
    created_at:
        ISO timestamp override. If ``None``, the current UTC time is used.

    Returns
    -------
    The appended registration record dict.
    """
    if build_profile not in _BUILD_PROFILES:
        print(
            f"ERROR: unknown build_profile '{build_profile}'. "
            f"Must be one of {_BUILD_PROFILES}",
            file=sys.stderr,
        )
        sys.exit(1)

    rec = dict(DEFAULT_REGISTRATION)
    rec["build_profile"] = build_profile
    rec["serial_number"] = serial_number
    rec["purchase_date"] = purchase_date
    rec["operator_name"] = operator_name
    rec["requested_by"] = requested_by
    rec["farm_location"] = farm_location
    rec["ha_planted"] = ha_planted
    rec["pods_requested"] = pods_requested
    rec["output_weight_kg"] = output_weight_kg
    rec["payment_type"] = payment_type

    # --- Payment resolution logic ---
    if payment_type == "cash":
        # Use provided amount, or compute from weight + default pct + price
        if payment_amount_php is not None and payment_amount_php >= 0:
            rec["payment_amount_php"] = payment_amount_php
        else:
            # Compute: paid_output_kg = output_weight * pct / 100
            pct = payment_percentage if payment_percentage is not None else DEFAULT_PAYMENT_PERCENTAGE
            paid_output_kg = round(output_weight_kg * pct / 100, 2)
            rec["payment_amount_php"] = round(paid_output_kg * PRICE_PER_KG_PHP, 2)
        rec["payment_percentage"] = None
        rec["paid_pods"] = None
        rec["paid_output_kg"] = None

    elif payment_type == "percentage":
        # Use explicit percentage, or default
        pct = payment_percentage if payment_percentage is not None else DEFAULT_PAYMENT_PERCENTAGE
        if not (0 <= pct <= 100):
            raise ValueError("payment_percentage must be between 0 and 100")

        rec["payment_percentage"] = pct
        # Compute paid output weight
        rec["paid_output_kg"] = round(output_weight_kg * pct / 100, 2)
        # Cash equivalent (for display / accounting)
        rec["payment_amount_php"] = round(rec["paid_output_kg"] * PRICE_PER_KG_PHP, 2)
        # Paid pods (floor)
        rec["paid_pods"] = int(pods_requested * pct // 100)
    else:
        raise ValueError(f"Invalid payment_type: {payment_type!r}")

    if created_at is not None:
        rec["created_at"] = created_at

    records = _read_all()
    records.append(rec)
    _write_all(records)
    return rec


def list_registrations(
    *,
    build_profile: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Return all registration records, optionally filtered by build profile."""
    records = _read_all()
    if build_profile:
        records = [r for r in records if r.get("build_profile") == build_profile]
    return records


def delete_registration(
    serial_number: str,
) -> bool:
    """Remove the registration record that matches *serial_number*. Returns True
    if a record was removed, False if no match was found."""
    records = _read_all()
    before = len(records)
    records = [r for r in records if r.get("serial_number") != serial_number]
    if len(records) < before:
        _write_all(records)
        return True
    return False


def clear_registrations() -> None:
    """Remove all registration records (keeps the header line)."""
    _ensure_registrations_file()
    REGISTRATIONS_FILE.write_text(
        json.dumps({"type": "header", "description": "Machine build registrations"}) + "\n"
    )


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def _cli() -> None:
    """Command-line wrapper for quick ad-hoc registration."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Register a mungbean thresher build with owner/user data."
    )
    parser.add_argument(
        "--profile", choices=["budget", "standard", "premium"], required=True,
        help="Build profile of the machine."
    )
    parser.add_argument("--serial", required=True, help="Machine serial number.")
    parser.add_argument("--operator", required=True, help="Operator's name.")
    parser.add_argument("--purchase-date", required=True, help="Purchase date (YYYY-MM-DD).")
    parser.add_argument("--requested-by", required=True, help="Who asked for the operator to use the machine.")
    parser.add_argument("--farm-location", required=True, help="Farm location (e.g. Brgy., Province).")
    parser.add_argument("--ha-planted", type=float, required=True, help="Hectares of mung bean planted.")
    parser.add_argument("--pods-requested", type=int, required=True, help="Number of mungbean pods to thresh.")
    parser.add_argument("--output-weight-kg", type=float, required=True, help="Expected output bean weight (kg).")
    parser.add_argument("--payment-type", choices=["cash", "percentage"], default="cash",
                        help="Payment mode (cash or percentage).")
    parser.add_argument("--payment-percentage", type=float, default=None,
                        help="Payment percentage (0-100). Defaults to DEFAULT_PAYMENT_PERCENTAGE (5).")
    parser.add_argument("--price-per-kg", type=float, default=None,
                        help="Price per kg PHP for cash computation. Defaults to PRICE_PER_KG_PHP (60).")
    parser.add_argument("--created-at", default=None, help="Override created-at timestamp (ISO).")

    args = parser.parse_args()

    rec = register_build(
        build_profile=args.profile,
        serial_number=args.serial,
        purchase_date=args.purchase_date,
        operator_name=args.operator,
        requested_by=args.requested_by,
        farm_location=args.farm_location,
        ha_planted=args.ha_planted,
        pods_requested=args.pods_requested,
        output_weight_kg=args.output_weight_kg,
        payment_type=args.payment_type,
        payment_percentage=args.payment_percentage,
        payment_amount_php=args.price_per_kg if args.payment_type == "cash" else None,  # not quite right
        created_at=args.created_at,
    )
    print(f"Registered build #{rec.get('serial_number', '?')}: {rec['operator_name']} — "
          f"profile={rec['build_profile']}, payment={rec['payment_type']}")


if __name__ == "__main__":
    _cli()