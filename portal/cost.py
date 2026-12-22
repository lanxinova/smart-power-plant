"""Integer-MW economic dispatch exercise over one hour of net generation."""
from fastapi import Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field

SCOPE = {"efficiency", "turbine", "metering", "procurement"}


class Case(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", allow_inf_nan=False)
    demand: int = Field(default=750, ge=420, le=960)
    coal_now: int = Field(default=480, ge=300, le=570)
    movement: int = Field(default=60, ge=0, le=270)
    coal_price: float = Field(default=850, ge=0, le=10000)
    gas_price: float = Field(default=2.4, ge=0, le=30)
    tariff: float = Field(default=425, ge=-1000, le=5000)


def cost(case, coal):
    gas = case.demand - coal
    # Quadratic part-load penalties. Display rounding follows minimization.
    tonnes = .41*coal + .00032*(coal-510)**2
    volume = 178*gas + .12*(gas-340)**2
    fuel = tonnes*case.coal_price + volume*case.gas_price
    variable = 23*coal + 14*gas
    return {"coal_mw": coal, "gas_mw": gas, "coal_t": tonnes, "gas_nm3": volume,
            "coal_cost": tonnes*case.coal_price, "gas_cost": volume*case.gas_price,
            "variable": variable, "cost": fuel+variable, "unit_cost": (fuel+variable)/case.demand,
            "margin": case.tariff*case.demand-fuel-variable}


def optimize(case):
    lower = max(300, case.demand-390, case.coal_now-case.movement)
    upper = min(570, case.demand-120, case.coal_now+case.movement)
    if not lower <= case.coal_now <= upper:
        raise HTTPException(422, "基线联合循环净出力须在 120 至 390 MW，请调整需求或燃煤出力")
    rows = [cost(case, mw) for mw in range(lower, upper+1)]
    base = rows[case.coal_now-lower]
    best = min(rows, key=lambda row: (row["cost"], abs(row["coal_mw"]-case.coal_now)))

    def display(row):
        return {key: round(value, 2) for key, value in row.items()}

    return {"cases": len(rows), "lower": lower, "upper": upper,
            "base": display(base), "best": display(best), "difference": round(base["cost"]-best["cost"], 2)}


def attach(app, users, current):
    @app.post("/api/cost")
    async def calculate(case: Case, name=Depends(current)):
        if not SCOPE <= set(users[name]["modules"]):
            raise HTTPException(403, "缺少成本比选所需的专业权限")
        return optimize(case)
