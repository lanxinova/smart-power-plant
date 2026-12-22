"""Synthetic records for isolated demo databases. Never target an existing installation."""
from datetime import datetime, timedelta, timezone
import json


def quality(db):
    from app.models.batch import CoalBatch
    from app.models.supplier import Supplier
    from app.models.test import QualityTest, TestType
    if db.query(QualityTest).first():
        return
    vendor = Supplier(name="模拟供应商", credit_score=100)
    db.add(vendor)
    db.flush()
    for i, value in enumerate((5000, 4000), 1):
        batch = CoalBatch(batch_number=f"Q-{i}", supplier_id=vendor.id)
        db.add(batch)
        db.flush()
        db.add(QualityTest(batch_id=batch.id, test_type=TestType.FACTORY,
                           test_time=datetime(2026, 12, 1, 7), calorific_value_net=value))


def yard(db):
    from app.models.yard import CoalYard
    from app.models.stock_in import StockIn
    from app.models.stock_out import StockOut, StockOutStatus
    if db.query(StockOut).first():
        return
    area = CoalYard(code="Y-01", name="仿真堆区", designated_coal_type="coal", capacity=1000)
    db.add(area)
    db.flush()
    rows = []
    for i, taken, balance in [(1, 6, 0), (2, 4, 6)]:
        at = datetime(2026, 11, 1 + i, 7)
        db.add(StockIn(stockin_no=f"IN-{i}", yard_id=area.id, coal_type="coal",
                       quantity=taken + balance, remaining_quantity=balance, stocked_at=at))
        rows.append(dict(stockin_no=f"IN-{i}", stocked_at=at.isoformat(),
                         taken=taken, remaining_after=balance))
    db.add(StockOut(stockout_no="OUT-1", yard_id=area.id, coal_type="coal", quantity=10,
                    destination="U-01", delivered_at=datetime(2026, 12, 1, 8),
                    fifo_breakdown=json.dumps(rows), status=StockOutStatus.COMPLETED))


def efficiency(db):
    from app.models.unit import CoalUnit
    if not db.query(CoalUnit).first():
        db.add(CoalUnit(code="U-01", name="仿真燃煤机组", capacity_mw=600,
                        design_net_coal_rate=300, design_boiler_eff=93, design_coal_lhv=21000))


def metering(db):
    from backend.models.gas_sources import GasSource, GasType
    from backend.models.metering_stations import MeteringStation
    from backend.models.gc_analyzers import GCAnalyzer
    from backend.models.metering_readings import MeteringReading
    from backend.models.gc_readings import GCReading
    if db.query(MeteringReading).first():
        return
    at = datetime(2026, 12, 1, 8, tzinfo=timezone.utc)
    source = GasSource(code="SRC-01", name="仿真管道", supplier="仿真气源", gas_type=GasType.PIPELINE)
    db.add(source)
    db.flush()
    station = MeteringStation(code="MS-01", name="仿真计量站", source_id=source.id,
                              design_pressure_kpa=3200, design_flow_min_nm3h=10000,
                              design_flow_max_nm3h=120000, verified_until=at + timedelta(days=180))
    db.add(station)
    db.flush()
    gc = GCAnalyzer(code="GC-01", model="DEMO", station_id=station.id,
                    next_calibration_at=at + timedelta(days=120))
    db.add(gc)
    db.flush()
    db.add(MeteringReading(station_id=station.id, ts=at, actual_volume_rate_m3h=2100,
                           normal_volume_rate_nm3h=65000, pressure_kpa=3101.32,
                           temperature_c=22, accumulated_volume_nm3=500000))
    db.add(GCReading(gc_id=gc.id, station_id=station.id, ts=at + timedelta(minutes=5),
                     ch4_pct=94.5, c2h6_pct=3.2, c3h8_pct=.8, n2_pct=1, co2_pct=.5,
                     hhv_mj_nm3=39.8, lhv_mj_nm3=35.88, wobbe_mj_nm3=48.2, density_kg_nm3=.71))


def turbine(db):
    from app.models.equipment import (CombinedCycleUnit, EquipmentStatus, GasTurbine,
                                      HRSGUnit, SteamTurbine)
    if db.query(GasTurbine).first():
        return
    gt = GasTurbine(code="GT-01", name="仿真燃机", manufacturer="DEMO", model="GT",
                    rated_power_mw=298, rated_heat_rate_kj_kwh=9100,
                    rated_efficiency=.395, status=EquipmentStatus.RUNNING)
    boiler = HRSGUnit(code="HRSG-01", name="模拟余热锅炉", rated_hp_steam_t_h=350,
                      rated_hp_pressure_mpa=12.5, rated_hp_temp_c=565)
    st = SteamTurbine(code="ST-01", name="仿真汽机", rated_power_mw=130)
    db.add_all([gt, boiler, st])
    db.flush()
    db.add(CombinedCycleUnit(code="CC-01", name="仿真联合循环", gas_turbine_id=gt.id,
                             hrsg_id=boiler.id, steam_turbine_id=st.id,
                             rated_total_power_mw=428, rated_cc_efficiency=.58,
                             status=EquipmentStatus.RUNNING))


SEEDS = {"quality": quality, "yard": yard, "efficiency": efficiency,
         "metering": metering, "turbine": turbine}
