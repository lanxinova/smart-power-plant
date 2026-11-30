export type Role = "viewer" | "analyst" | "reviewer" | "supervisor";
export type Entry = Record<string, string | number | null>;
export const labels: Record<string, string> = {
  medium: "介质",
  point: "测点",
  indicator: "指标",
  unit: "单位",
  condition: "适用工况",
  basis: "评价依据",
  version: "版本",
  effective_from: "生效日期（UTC）",
  operator: "触发运算符",
  standard_limit: "质量标准界限",
  warning_limit: "预警界限",
  abnormal_limit: "异常界限",
  lower_standard: "质量标准下限",
  lower_warning: "预警下限",
  lower_abnormal: "异常下限",
  level: "异常等级",
  source: "来源文件",
  clause: "条款号",
  sample_no: "样品编号",
  sampled_at: "采样时间（含时区）",
  method: "化验方法",
  value: "化验值",
  instrument_id: "配对仪表编号",
  instrument_value: "仪表值",
  water: "水",
  steam: "蒸汽",
  oil: "油",
  reading: "化验测值",
  deviation: "仪表绝对偏差",
  outside: "超出双侧界限",
  gt: "大于",
  ge: "大于等于",
  lt: "小于",
  le: "小于等于",
  normal: "正常",
  warning: "预警",
  off_standard: "偏离质量标准",
  abnormal: "正式异常",
  open: "待报告",
  reported: "已报告",
  reviewed: "已复核",
  approved: "已批准",
  archived: "已归档",
  report: "提交报告",
  review: "复核",
  approve: "批准",
  archive: "归档",
  escalate: "升级",
  analyst: "化验员",
  reviewer: "复核员",
  supervisor: "主管",
  viewer: "只读",
};
export const label = (s: string) => labels[s] ?? s;
export const scope = {
  medium: "water",
  point: "SIM-01",
  indicator: "示例指标",
  unit: "mg/L",
  condition: "培训",
  basis: "reading",
};
export const rule: Entry = {
  ...scope,
  version: 1,
  effective_from: "2026-01-01",
  operator: "outside",
  standard_limit: 10,
  warning_limit: 12,
  abnormal_limit: 15,
  lower_standard: 6,
  lower_warning: 4,
  lower_abnormal: 2,
  level: 1,
  source: "DEMO-A",
  clause: "1.1",
};
export const sample: Entry = {
  ...scope,
  sample_no: "SIM-001",
  sampled_at: "2026-02-01T10:00:00Z",
  method: "模拟法",
  value: 16,
  instrument_id: null,
  instrument_value: null,
};
export const choices: Record<string, string[]> = {
  medium: ["water", "steam", "oil"],
  basis: ["reading", "deviation"],
  unit: ["mg/L", "µg/L", "µS/cm", "pH", "mg/kg", "%"],
  operator: ["outside", "gt", "ge", "lt", "le"],
};
export interface Rule {
  id: string;
  version: number;
  point: string;
  indicator: string;
  unit: string;
  source: string;
  clause: string;
  effective_from: string;
}
export interface Sample {
  sampled_at: string;
  method: string;
  instrument_id: string | null;
  instrument_value: number | null;
  sample_no: string;
  rule: Rule;
  value: number;
  unit: string;
  judgment: string;
  evaluated_value: number;
}
export interface Case {
  sample_no: string;
  status: string;
  level: number;
  due_at: string;
  revision: number;
  overdue: boolean;
  history: { note: string; action: string; actor: string; at: string }[];
}
