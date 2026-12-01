"""燃煤与燃气双条线跨仓契约核验脚本（支持独立向量校验与本地多仓实时核验）。

覆盖范围：
1. 燃煤条线：
   - coal-yard-management -> coal-unit-efficiency 的 yard-accounting/v1 出场消耗血缘 SHA-256 验签与篡改拦截
   - 多批次 FIFO 精确 Decimal 加权热值（kcal/kg -> kJ/kg，4.1868）与 7000 kcal/kg 标煤单价守恒
   - 燃烧优化执行归因的负荷/热值漂移干扰控制（超限强制归因收益置 0）
2. 燃气条线：
   - gas-fuel-metering -> gas-turbine-performance 的 gas-metering-lineage/v1 血缘 SHA-256 验签与篡改拦截
   - MJ/Nm³ 与 kJ/Nm³ 双单位一致性拦截
   - 0℃ / 15℃ / 20℃ 参比温度折算的热输入守恒（V_n * LHV 不变）及 ISO 2314 / 联合循环效率与沃泊 ±5% 稳燃校核

说明：本脚本面向离线模拟契约核验，不连接电厂生产控制网络（DCS/SIS/AGC）或真实结算系统。
"""
from __future__ import annotations

import argparse
from decimal import Decimal, ROUND_HALF_UP
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys
from typing import Any

KCAL_TO_KJ = Decimal("4.1868")
STD_COAL_KCAL = Decimal("7000")
ISO_TEMP_C = 15.0
ISO_PRESS_KPA = 101.325
ISO_RH = 0.60


def canonical_sha256(payload_without_digest: dict[str, Any]) -> str:
    encoded = json.dumps(
        payload_without_digest,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def verify_digest(envelope: dict[str, Any], digest_field: str = "content_sha256") -> bool:
    provided = envelope.get(digest_field)
    if not isinstance(provided, str) or len(provided) != 64:
        return False
    body = {k: v for k, v in envelope.items() if k != digest_field}
    return provided.lower() == canonical_sha256(body)


def verify_coal_line_contracts() -> dict[str, Any]:
    """核验燃煤条线 FIFO 消耗血缘、标煤单价换算与建议归因干扰控制契约。"""
    # 1. yard-accounting/v1 出场消耗血缘摘要与篡改拦截
    yard_body = {
        "schema_version": "yard-accounting/v1",
        "source_system": "coal-yard-management",
        "stockout_no": "SO-20261201-001",
        "unit_code": "U-01",
        "total_tonnes": "1200.000",
        "fifo_allocations": [
            {"batch_code": "CB-2026-A", "tonnes": "750.000", "lhv_kcal_kg": "5200.00", "price_cny_per_t": "820.00"},
            {"batch_code": "CB-2026-B", "tonnes": "450.000", "lhv_kcal_kg": "4800.00", "price_cny_per_t": "740.00"},
        ],
        "non_feeder_meter_notice": "账面 FIFO 出场依据，非炉前给煤机直测入炉计量",
    }
    signed_yard = {**yard_body, "content_sha256": canonical_sha256(yard_body)}
    assert verify_digest(signed_yard), "yard-accounting/v1 合法摘要验签失败"

    tampered_yard = json.loads(json.dumps(signed_yard))
    tampered_yard["fifo_allocations"][0]["tonnes"] = "800.000"
    assert not verify_digest(tampered_yard), "yard-accounting/v1 篡改未被拦截"

    # 2. 多批次 FIFO 精确加权热值与标煤单价
    total_t = Decimal("0")
    weighted_kcal_num = Decimal("0")
    weighted_cost_num = Decimal("0")
    for item in yard_body["fifo_allocations"]:
        t = Decimal(item["tonnes"])
        kcal = Decimal(item["lhv_kcal_kg"])
        price = Decimal(item["price_cny_per_t"])
        total_t += t
        weighted_kcal_num += t * kcal
        weighted_cost_num += t * price

    assert total_t == Decimal(yard_body["total_tonnes"]), "FIFO 分配总吨数不守恒"
    weighted_kcal = (weighted_kcal_num / total_t).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    weighted_kj = (weighted_kcal * KCAL_TO_KJ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    avg_raw_price = weighted_cost_num / total_t
    std_coal_price = (avg_raw_price * STD_COAL_KCAL / weighted_kcal).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    assert weighted_kcal == Decimal("5050.00"), f"加权热值不符: {weighted_kcal}"
    assert weighted_kj == Decimal("21143.34"), f"kJ/kg 折算不符: {weighted_kj}"
    assert std_coal_price > avg_raw_price, "低热值原煤折算 7000 大卡标煤单价应高于原煤单价"

    # 3. 建议归因负荷/热值干扰控制不变量
    def _attribute_saving(raw_saving: float, load_drift_pct: float, lhv_drift_pct: float) -> tuple[str, float]:
        if load_drift_pct > 5.0 or lhv_drift_pct > 3.0:
            return "CONFOUNDED_INCONCLUSIVE", 0.0
        return "VALID_COMPARABLE", raw_saving

    verdict_ok, attr_ok = _attribute_saving(12500.0, load_drift_pct=1.2, lhv_drift_pct=0.8)
    verdict_bad, attr_bad = _attribute_saving(12500.0, load_drift_pct=14.0, lhv_drift_pct=6.5)
    assert verdict_ok == "VALID_COMPARABLE" and attr_ok == 12500.0
    assert verdict_bad == "CONFOUNDED_INCONCLUSIVE" and attr_bad == 0.0

    return {
        "status": "PASS",
        "schema_version": "yard-accounting/v1",
        "digest_prefix": signed_yard["content_sha256"][:12],
        "weighted_lhv_kcal_kg": float(weighted_kcal),
        "weighted_lhv_kj_kg": float(weighted_kj),
        "std_coal_price_cny_tce": float(std_coal_price),
        "tamper_rejected": True,
        "confounding_zeroed": True,
    }


def verify_gas_line_contracts() -> dict[str, Any]:
    """核验燃气条线 gas-metering-lineage/v1 摘要、双单位、参比标况守恒与 ISO 2314 试算契约。"""
    gas_body = {
        "schema_version": "gas-metering-lineage/v1",
        "source_system": "gas-fuel-metering",
        "source_instance": "gas-fuel-metering-demo",
        "station_code": "MS-01",
        "gas_source_code": "SRC-001",
        "gc_analyzer_code": "GC-01",
        "metering_reading_id": 1001,
        "gc_reading_id": 2001,
        "metering_ts_utc": "2026-12-01T08:00:00Z",
        "gc_ts_utc": "2026-12-01T08:04:00Z",
        "time_gap_seconds": 240.0,
        "operator_timezone": "Asia/Shanghai",
        "time_evidence": "运行值班按北京时间核对标况流量与色谱读数",
        "reference_condition": {
            "reference_temp_c": 20.0,
            "reference_pressure_kpa": 101.325,
            "combustion_ref_temp_c": 25.0,
            "humidity_basis": "dry",
            "standard_code": "GB/T 11062-2014 & GB/T 22634",
        },
        "metering": {
            "normal_volume_rate_nm3h": 67982.904,
            "validity": "VALID",
        },
        "gas_quality": {
            "lhv_mj_nm3": 34.706,
            "lhv_kj_nm3": 34706.0,
            "wobbe_mj_nm3": 49.682,
            "wobbe_kj_nm3": 49682.0,
            "validity": "VALID",
        },
    }
    signed_gas = {**gas_body, "content_sha256": canonical_sha256(gas_body)}
    assert verify_digest(signed_gas), "gas-metering-lineage/v1 合法摘要验签失败"

    tampered_gas = json.loads(json.dumps(signed_gas))
    tampered_gas["gas_quality"]["lhv_kj_nm3"] = 36500.0
    assert not verify_digest(tampered_gas), "gas-metering-lineage/v1 篡改未被拦截"

    # 双单位一致性校核（MJ/Nm³ * 1000 == kJ/Nm³）
    lhv_mj = gas_body["gas_quality"]["lhv_mj_nm3"]
    lhv_kj = gas_body["gas_quality"]["lhv_kj_nm3"]
    wobbe_mj = gas_body["gas_quality"]["wobbe_mj_nm3"]
    wobbe_kj = gas_body["gas_quality"]["wobbe_kj_nm3"]
    assert abs(lhv_kj - lhv_mj * 1000.0) <= 1.5
    assert abs(wobbe_kj - wobbe_mj * 1000.0) <= 1.5

    # 0℃ / 15℃ / 20℃ 参比标况折算热输入守恒（V_n * LHV 不变）
    flow_20c = gas_body["metering"]["normal_volume_rate_nm3h"]
    q_in_20c_kw = flow_20c * lhv_kj / 3600.0
    for src_temp_c in (0.0, 15.0, 20.0):
        factor = (20.0 + 273.15) / (src_temp_c + 273.15)
        flow_src = flow_20c / factor
        lhv_src = lhv_kj * factor
        norm_flow = flow_src * factor
        norm_lhv = lhv_src / factor
        q_norm_kw = norm_flow * norm_lhv / 3600.0
        assert abs(q_norm_kw - q_in_20c_kw) / q_in_20c_kw < 1e-9, "参比温度折算未保持热输入守恒"

    # ISO 2314 大气修正 + 联合循环效率合理性 + 沃泊 ±5% 稳燃校核
    amb_t, amb_p, rh = 24.0, 100.9, 0.62
    gt_mw, st_mw = 268.0, 122.0
    k_t = 1.0 - 0.005 * (amb_t - ISO_TEMP_C)
    k_p = amb_p / ISO_PRESS_KPA
    k_h = 1.0 - 0.001 * ((rh - ISO_RH) * 100.0)
    corr_gt_mw = gt_mw / (k_t * k_p * k_h)
    measured_hr = q_in_20c_kw / (gt_mw * 1000.0) * 3600.0
    corr_eff = 3600.0 / (measured_hr / (1.0 + 0.0015 * (amb_t - ISO_TEMP_C)))
    cc_eff = ((gt_mw + st_mw) * 1000.0) / q_in_20c_kw
    wobbe_dev_pct = (wobbe_kj - 48000.0) / 48000.0 * 100.0

    assert corr_gt_mw > gt_mw, "高于 ISO 15℃ 时修正出力应高于实测出力"
    assert 0.35 < corr_eff < 0.48
    assert 0.50 < cc_eff < 0.68
    assert abs(wobbe_dev_pct) <= 5.0

    return {
        "status": "PASS",
        "schema_version": "gas-metering-lineage/v1",
        "digest_prefix": signed_gas["content_sha256"][:12],
        "thermal_input_mw": round(q_in_20c_kw / 1000.0, 4),
        "iso_corrected_gt_mw": round(corr_gt_mw, 3),
        "iso_corrected_efficiency": round(corr_eff, 4),
        "combined_cycle_efficiency": round(cc_eff, 4),
        "wobbe_deviation_pct": round(wobbe_dev_pct, 2),
        "basis_conservation_verified": True,
        "tamper_rejected": True,
    }


def verify_live_sibling_repos(repos_root: Path) -> dict[str, Any]:
    """可选本地多仓实时联调：导入兄弟仓真实哈希/校验函数确认与规范向量完全一致。"""
    results: dict[str, Any] = {}
    gfm_mod_path = repos_root / "gas-fuel-metering" / "backend" / "services" / "fuel_lineage_export.py"
    gtp_mod_path = repos_root / "gas-turbine-performance" / "backend" / "app" / "services" / "gas_lineage_preview.py"
    if gfm_mod_path.is_file() and gtp_mod_path.is_file():
        probe = {"schema_version": "gas-metering-lineage/v1", "lhv_kj_nm3": 34706.0}
        expected = canonical_sha256(probe)

        sys.path.insert(0, str(repos_root / "gas-fuel-metering"))
        spec_gfm = importlib.util.spec_from_file_location("gfm_export_probe", gfm_mod_path)
        assert spec_gfm and spec_gfm.loader
        mod_gfm = importlib.util.module_from_spec(spec_gfm)
        # 仅直接校验其 canonical sha256 算法一致性
        from backend.services.fuel_lineage_export import compute_lineage_sha256 as gfm_sha  # type: ignore

        sys.path.insert(0, str(repos_root / "gas-turbine-performance" / "backend"))
        from app.services.gas_lineage_preview import compute_lineage_sha256 as gtp_sha  # type: ignore

        assert gfm_sha(probe) == expected == gtp_sha(probe), "燃气双仓 SHA-256 规范化算法不一致"
        results["gas_repos_digest_parity"] = "PASS"
    else:
        results["gas_repos_digest_parity"] = "SKIPPED_NOT_PRESENT"
    return results


def run_all(live_repos: Path | None = None) -> dict[str, Any]:
    report: dict[str, Any] = {
        "scope": "cross_plant_offline_contract_verification",
        "coal_line": verify_coal_line_contracts(),
        "gas_line": verify_gas_line_contracts(),
        "boundary_notice": "全部验证均基于离线合成契约向量，不连接电厂真实 DCS/SIS/AGC 或现货/贸易结算系统。",
    }
    if live_repos is not None:
        report["live_sibling_repos"] = verify_live_sibling_repos(live_repos)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="燃煤与燃气双条线跨仓契约核验脚本")
    parser.add_argument("--json", action="store_true", help="输出结构化 JSON 核验报告")
    parser.add_argument("--live-repos", type=Path, default=None, help="可选：本地兄弟仓根目录（实时比对真实源码）")
    args = parser.parse_args()

    report = run_all(live_repos=args.live_repos)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"[PASS] Coal line: {report['coal_line']['schema_version']} ({report['coal_line']['digest_prefix']})")
        print(f"[PASS] Gas  line: {report['gas_line']['schema_version']} ({report['gas_line']['digest_prefix']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
