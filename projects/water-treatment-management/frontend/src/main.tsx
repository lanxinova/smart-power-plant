import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import "./style.css";

type Role = "viewer" | "operator" | "reviewer" | "supervisor";

interface WaterLine {
  line_id: string;
  name: string;
  baseline: {
    device: string;
    condition: string;
    flux_lmh: number;
    tmp_bar: number;
    warn_permeability_pct: number;
    abnormal_permeability_pct: number;
    min_recovery_pct: number;
  };
}

interface TrendPoint {
  shift_id: string;
  started_at: string;
  status: string;
  condition: string;
  water_recovery_pct: number | null;
  relative_permeability_pct: number | null;
  cost_per_product_m3: number | null;
  unavailable_reason: string | null;
}

interface LineSummary {
  line: WaterLine;
  shift_count: number;
  totals: {
    feed_m3: number;
    product_m3: number;
    discharge_m3: number;
    direct_cost_cny: number;
    water_recovery_pct: number | null;
    cost_per_product_m3: number | null;
  };
  trend_series: TrendPoint[];
}

interface AnomalyItem {
  shift_id: string;
  line_id: string;
  severity: string;
  status: string;
  revision: number;
  triggers: string[];
  history: { at: string; actor: string; event: string; note: string }[];
}

interface AuditRow {
  id: string;
  occurred_at: string;
  actor: string;
  action: string;
  subject: string;
}

function authHeader(role: Role, pw: string): string {
  return "Basic " + btoa(`${role}:${pw}`);
}

async function requestApi<T>(path: string, auth: string, body?: unknown): Promise<T> {
  const res = await fetch("/api/" + path, {
    method: body === undefined ? "GET" : "POST",
    headers: { Authorization: auth, "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const data = await res.json();
  if (!res.ok) {
    const detail = Array.isArray(data.detail)
      ? data.detail.map((e: { loc: string[]; msg: string }) => `${e.loc.slice(1).join(".")}: ${e.msg}`).join("；")
      : data.detail;
    throw new Error(detail || `HTTP ${res.status}`);
  }
  return data as T;
}

function TrendSvg({ points }: { points: TrendPoint[] }) {
  if (!points.length) {
    return <p>暂无班次趋势数据，请先以操作员或主管录入模拟班次。</p>;
  }
  const w = 760;
  const h = 210;
  const pad = 36;
  const xAt = (idx: number) =>
    points.length === 1 ? w / 2 : pad + (idx * (w - pad * 2)) / (points.length - 1);
  const yAtPct = (val: number) => h - pad - (Math.min(Math.max(val, 0), 110) / 110) * (h - pad * 2);

  const recCoords = points
    .map((p, i) => (p.water_recovery_pct != null ? `${xAt(i)},${yAtPct(p.water_recovery_pct)}` : null))
    .filter(Boolean)
    .join(" ");
  const permCoords = points
    .map((p, i) => (p.relative_permeability_pct != null ? `${xAt(i)},${yAtPct(p.relative_permeability_pct)}` : null))
    .filter(Boolean)
    .join(" ");

  return (
    <svg viewBox={`0 0 ${w} ${h}`} style={{ width: "100%", maxHeight: 230, background: "#fbfdfe", border: "1px solid #e1ebf0", borderRadius: 4 }}>
      <line x1={pad} y1={h - pad} x2={w - pad} y2={h - pad} stroke="#9fb3c0" />
      <line x1={pad} y1={pad} x2={pad} y2={h - pad} stroke="#9fb3c0" />
      {recCoords && <polyline fill="none" stroke="#0f6cbd" strokeWidth="2.5" points={recCoords} />}
      {permCoords && <polyline fill="none" stroke="#d97706" strokeWidth="2.5" strokeDasharray="5,3" points={permCoords} />}
      {points.map((p, i) => (
        <g key={p.shift_id}>
          {p.water_recovery_pct != null && (
            <circle cx={xAt(i)} cy={yAtPct(p.water_recovery_pct)} r={4} fill="#0f6cbd" />
          )}
          {p.relative_permeability_pct != null && (
            <circle cx={xAt(i)} cy={yAtPct(p.relative_permeability_pct)} r={4} fill="#d97706" />
          )}
          <text x={xAt(i)} y={h - 12} textAnchor="middle" fontSize="11" fill="#475467">
            {p.shift_id}
          </text>
        </g>
      ))}
      <text x={w - 220} y={22} fontSize="12" fill="#0f6cbd">实线：回收率 (%)</text>
      <text x={w - 115} y={22} fontSize="12" fill="#d97706">虚线：相对渗透率 (%)</text>
    </svg>
  );
}

function App() {
  const [role, setRole] = useState<Role>("supervisor");
  const [password, setPassword] = useState("supervisor-demo");
  const [lines, setLines] = useState<WaterLine[]>([]);
  const [selectedLine, setSelectedLine] = useState("");
  const [summary, setSummary] = useState<LineSummary | null>(null);
  const [anomalies, setAnomalies] = useState<AnomalyItem[]>([]);
  const [audits, setAudits] = useState<AuditRow[]>([]);
  const [error, setError] = useState("");
  const [shiftSeq, setShiftSeq] = useState(1);
  const [fluxInput, setFluxInput] = useState(40);
  const [noteInput, setNoteInput] = useState("模拟执行次氯酸钠加强反洗并复测压差");

  const auth = authHeader(role, password);

  async function refresh(targetLine = selectedLine) {
    try {
      setError("");
      const allLines = await requestApi<WaterLine[]>("lines", auth);
      setLines(allLines);
      const activeId = targetLine || allLines[0]?.line_id || "";
      setSelectedLine(activeId);
      if (activeId) {
        const sum = await requestApi<LineSummary>(`lines/${activeId}/summary`, auth);
        setSummary(sum);
        const anom = await requestApi<AnomalyItem[]>(`anomalies?line_id=${activeId}`, auth);
        setAnomalies(anom);
      } else {
        setSummary(null);
        setAnomalies([]);
      }
      if (role === "reviewer" || role === "supervisor") {
        setAudits(await requestApi<AuditRow[]>("audit", auth));
      } else {
        setAudits([]);
      }
    } catch (e) {
      setError((e as Error).message);
    }
  }

  useEffect(() => {
    refresh();
  }, [role, password]);

  async function createDemoLine() {
    try {
      const created = await requestApi<WaterLine>("lines", auth, {
        line_id: "LINE-SIM-UF01",
        name: "模拟一号超滤制水线",
        nodes: [
          { id: "SIM-FEED", name: "虚构进水" },
          { id: "SIM-UF", name: "虚构超滤" },
          { id: "SIM-PRODUCT", name: "虚构合格产水" },
          { id: "SIM-DISCHARGE", name: "虚构排放" },
        ],
        edges: [
          ["SIM-FEED", "SIM-UF"],
          ["SIM-UF", "SIM-PRODUCT"],
          ["SIM-UF", "SIM-DISCHARGE"],
        ],
        baseline: {
          device: "SIM-UF",
          condition: "SIM-A",
          flux_lmh: 50,
          tmp_bar: 0.5,
          warn_permeability_pct: 85,
          abnormal_permeability_pct: 75,
          min_recovery_pct: 70,
        },
        tariff: { currency: "CNY", power_per_kwh: 0.5, feed_per_m3: 0.1, discharge_per_m3: 0.2 },
      });
      await refresh(created.line_id);
    } catch (e) {
      setError((e as Error).message);
    }
  }

  async function addDemoShift() {
    if (!selectedLine) return;
    const startHour = (shiftSeq - 1) * 8;
    const startDate = new Date(Date.UTC(2026, 0, 1, startHour, 0, 0)).toISOString();
    const endDate = new Date(Date.UTC(2026, 0, 1, startHour + 8, 0, 0)).toISOString();
    try {
      await requestApi("shifts", auth, {
        shift_id: `SIM-${String(shiftSeq).padStart(2, "0")}`,
        line_id: selectedLine,
        device: "SIM-UF",
        status: "running",
        condition: "SIM-A",
        started_at: startDate,
        ended_at: endDate,
        feed_m3: 200,
        product_m3: 160,
        discharge_m3: 40,
        power_kwh: 48,
        consumables_cny: 16,
        flux_lmh: fluxInput,
        tmp_bar: 0.5,
      });
      setShiftSeq((n) => n + 1);
      await refresh(selectedLine);
    } catch (e) {
      setError((e as Error).message);
    }
  }

  return (
    <div className="wrap">
      <header>
        <div>
          <h2 style={{ margin: 0 }}>制水管理工作台</h2>
          <span className="badge">离线培训与辅助管理台账 · 仅使用虚构制水线数据</span>
        </div>
        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <select
            value={role}
            onChange={(e) => {
              const r = e.target.value as Role;
              setRole(r);
              setPassword(`${r}-demo`);
            }}
          >
            <option value="supervisor">主管 (supervisor)</option>
            <option value="operator">运行员 (operator)</option>
            <option value="reviewer">复核员 (reviewer)</option>
            <option value="viewer">只读 (viewer)</option>
          </select>
          <input value={password} onChange={(e) => setPassword(e.target.value)} style={{ width: 140 }} />
          <button className="secondary" onClick={() => refresh()}>刷新</button>
        </div>
      </header>

      <div className="notice">
        边界声明：本系统无现场 PLC/DCS 协议适配器，仅用于离线培训与模拟水量闭合、同工况膜相对渗透率趋势及异常复核闭环演示；现场执行以批准的运行规程为准。
      </div>

      {error && <div className="error">{error}</div>}

      <div className="card" style={{ display: "flex", flexWrap: "wrap", gap: 12, alignItems: "flex-end" }}>
        <button onClick={createDemoLine} disabled={role !== "supervisor"}>
          1. 主管创建示例超滤线 (LINE-SIM-UF01)
        </button>
        <label>
          当前制水线
          <select value={selectedLine} onChange={(e) => refresh(e.target.value)}>
            <option value="">-- 请选择 --</option>
            {lines.map((l) => (
              <option key={l.line_id} value={l.line_id}>{l.line_id} · {l.name}</option>
            ))}
          </select>
        </label>
        <label>
          模拟通量 (LMH，基线 50)
          <input type="number" value={fluxInput} onChange={(e) => setFluxInput(Number(e.target.value))} style={{ width: 110 }} />
        </label>
        <button onClick={addDemoShift} disabled={!selectedLine || (role !== "operator" && role !== "supervisor")}>
          2. 登记闭合班次 SIM-{String(shiftSeq).padStart(2, "0")}
        </button>
      </div>

      {summary && (
        <>
          <div className="grid">
            <div className="card">
              <div>累计合格产水 / 总进水</div>
              <div className="kpi-val">{summary.totals.product_m3} / {summary.totals.feed_m3} m³</div>
            </div>
            <div className="card">
              <div>累计回收率</div>
              <div className="kpi-val">
                {summary.totals.water_recovery_pct != null ? `${summary.totals.water_recovery_pct.toFixed(2)} %` : "—"}
              </div>
            </div>
            <div className="card">
              <div>累计直接成本</div>
              <div className="kpi-val">¥ {summary.totals.direct_cost_cny.toFixed(2)}</div>
            </div>
            <div className="card">
              <div>单位合格产水成本</div>
              <div className="kpi-val">
                {summary.totals.cost_per_product_m3 != null ? `¥ ${summary.totals.cost_per_product_m3.toFixed(3)} / m³` : "零产水"}
              </div>
            </div>
          </div>

          <div className="card">
            <h3 style={{ marginTop: 0 }}>回收率与同工况膜相对渗透率趋势</h3>
            <TrendSvg points={summary.trend_series} />
          </div>
        </>
      )}

      <div className="card">
        <h3 style={{ marginTop: 0 }}>膜指标与回收率异常复核闭环</h3>
        <div style={{ marginBottom: 10 }}>
          <input
            value={noteInput}
            onChange={(e) => setNoteInput(e.target.value)}
            style={{ width: "100%", maxWidth: 460 }}
            placeholder="处置措施或复核意见"
          />
        </div>
        <table>
          <thead>
            <tr>
              <th>班次</th>
              <th>级别</th>
              <th>状态 (版本)</th>
              <th>触发依据</th>
              <th>闭环操作</th>
            </tr>
          </thead>
          <tbody>
            {anomalies.map((a) => (
              <tr key={a.shift_id}>
                <td>{a.shift_id}</td>
                <td>{a.severity}</td>
                <td className={a.status === "VERIFIED" ? "tag-ok" : "tag-open"}>
                  {a.status} (v{a.revision})
                </td>
                <td>{a.triggers.join("；")}</td>
                <td style={{ display: "flex", gap: 6 }}>
                  <button
                    disabled={(role !== "operator" && role !== "supervisor") || (a.status !== "OPEN" && a.status !== "RETURNED")}
                    onClick={async () => {
                      try {
                        await requestApi(`anomalies/${a.shift_id}/action`, auth, { revision: a.revision, action_note: noteInput });
                        await refresh();
                      } catch (e) {
                        setError((e as Error).message);
                      }
                    }}
                  >
                    提交处置
                  </button>
                  <button
                    disabled={(role !== "reviewer" && role !== "supervisor") || a.status !== "ACTION_TAKEN"}
                    onClick={async () => {
                      try {
                        await requestApi(`anomalies/${a.shift_id}/review`, auth, { revision: a.revision, passed: true, review_note: noteInput });
                        await refresh();
                      } catch (e) {
                        setError((e as Error).message);
                      }
                    }}
                  >
                    复核销号
                  </button>
                </td>
              </tr>
            ))}
            {!anomalies.length && (
              <tr><td colSpan={5}>暂无异常单</td></tr>
            )}
          </tbody>
        </table>
      </div>

      {(role === "reviewer" || role === "supervisor") && (
        <div className="card">
          <h3 style={{ marginTop: 0 }}>写入审计留痕（仅复核员与主管可见）</h3>
          <table>
            <thead>
              <tr><th>UTC 时间</th><th>角色</th><th>动作</th><th>对象</th></tr>
            </thead>
            <tbody>
              {audits.slice(0, 10).map((r) => (
                <tr key={r.id}>
                  <td>{r.occurred_at}</td><td>{r.actor}</td><td>{r.action}</td><td>{r.subject}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

createRoot(document.getElementById("root")!).render(<App />);
