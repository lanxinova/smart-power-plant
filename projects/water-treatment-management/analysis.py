"""Analyze a synthetic water-treatment ledger. Standard library only."""
import argparse
import json
from datetime import datetime
from decimal import Decimal
from pathlib import Path


def number(row, key):
    value = row[key]
    if type(value) not in (float, int, Decimal):
        raise ValueError(f"{key}: requires a number")
    result = Decimal(str(value))
    if not result.is_finite() or not 0 <= result <= 10**12:
        raise ValueError(f"{key}: outside supported finite range")
    return result


def timestamp(value):
    moment = datetime.fromisoformat(value)
    if moment.utcoffset() is None:
        raise ValueError("shift timestamps require a timezone")
    return moment


def ratio(numerator, denominator):
    return float(round(numerator / denominator, 6)) if denominator else None


def membrane_index(shift, baseline, reference):
    if shift["status"] != "running":
        return None, "设备未运行"
    if shift["condition"] != baseline["condition"]:
        return None, "基线工况不符"
    if shift.get("flux_lmh") is None or shift.get("tmp_bar") is None:
        return None, "通量或压差缺测"
    flux, pressure = number(shift, "flux_lmh"), number(shift, "tmp_bar")
    if pressure == 0:
        raise ValueError("运行班次跨膜压差必须大于零")
    return ratio(100 * flux, pressure * reference), None


def analyze(data):
    topology = {node["id"]: node["name"] for node in data["nodes"]}
    if not topology or len(topology) != len(data["nodes"]):
        raise ValueError("拓扑设备标识须唯一")
    for source, destination in data["edges"]:
        if source == destination or source not in topology or destination not in topology:
            raise ValueError("无效拓扑连接")
    baseline, tariff = data["baseline"], data["tariff"]
    if baseline["device"] not in topology or tariff["currency"] != "CNY":
        raise ValueError("基线设备或币种无效")
    flux, pressure = number(baseline, "flux_lmh"), number(baseline, "tmp_bar")
    if not flux or not pressure:
        raise ValueError("基线通量和跨膜压差须大于零")
    reference = flux / pressure
    power_price, feed_price, discharge_price = (
        number(tariff, field) for field in ("power_per_kwh", "feed_per_m3", "discharge_per_m3")
    )
    ledger, shift_ids = [], set()
    feed_total = product_total = discharge_total = cost_total = Decimal(0)
    last_end = None
    for shift in sorted(data["shifts"], key=lambda row: timestamp(row["started_at"])):
        start, end = timestamp(shift["started_at"]), timestamp(shift["ended_at"])
        if shift["shift_id"] in shift_ids or end <= start or (last_end and start < last_end):
            raise ValueError("班次编号重复或时间段无效、重叠")
        if shift["device"] != baseline["device"] or shift["status"] not in ("running", "idle", "maintenance"):
            raise ValueError("设备关联或状态无效")
        last_end = end
        shift_ids.add(shift["shift_id"])
        feed, product, discharge = (number(shift, key) for key in ("feed_m3", "product_m3", "discharge_m3"))
        if abs(feed - product - discharge) > Decimal("0.001"):
            raise ValueError("班次进水与产水、排放不闭合")
        if product and shift["status"] != "running":
            raise ValueError("停运设备不能登记合格产水")
        for key in ("flux_lmh", "tmp_bar"):
            if shift.get(key) is not None:
                number(shift, key)
        cost = (power_price * number(shift, "power_kwh") + feed_price * feed
                + discharge_price * discharge + number(shift, "consumables_cny"))
        index, reason = membrane_index(shift, baseline, reference)
        feed_total += feed
        product_total += product
        discharge_total += discharge
        cost_total += cost
        ledger.append({**shift, "direct_cost_cny": float(cost), "cost_per_product_m3": ratio(cost, product),
                       "relative_permeability_pct": index, "unavailable_reason": reason})
    return {"nodes": data["nodes"], "edges": data["edges"], "baseline": baseline, "tariff": tariff,
            "shifts": ledger, "totals": {"feed_m3": float(feed_total), "product_m3": float(product_total),
                                       "discharge_m3": float(discharge_total), "direct_cost_cny": float(cost_total),
                                       "water_recovery_pct": ratio(100 * product_total, feed_total),
                                       "cost_per_product_m3": ratio(cost_total, product_total)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    args = parser.parse_args()
    try:
        result = analyze(json.loads(args.ledger.read_text(encoding="utf-8")))
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    except (OSError, TypeError, KeyError, ValueError, ArithmeticError) as exc:
        parser.exit(2, f"制水台账无效：{exc}\n")


if __name__ == "__main__":
    main()
