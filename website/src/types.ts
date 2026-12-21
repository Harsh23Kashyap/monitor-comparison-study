export type RuleId = "paper" | "c_or_d" | "not_a";

export interface Cell { tp: number; n_side: number; tn: number; n_main: number; gmean2: number }

export interface ObjectiveCell { a: Cell; b: Cell; gap: number; ci: [number, number] }

export interface Rule {
  label: string;
  mean_gap: number;
  fixed_ci: [number, number];
  two_stage_ci: [number, number];
  objectives: Record<string, ObjectiveCell>;
}

export interface Disagreement {
  a_only_c: number;
  b_answer_when_only_a: Record<string, number>;
  b_only_c: number;
  a_answer_when_only_b: Record<string, number>;
}

export interface Comparison {
  id: string;
  key: string;
  label: string;
  a_name: string;
  b_name: string;
  objectives: string[];
  rules: Record<RuleId, Rule>;
  disagreement: Record<string, Disagreement>;
  pairing: Record<string, { side_pairs: number; main_pairs: number }>;
}

export interface Transitions { key: string; pooled_side: Record<string, number> }

export interface ReproRow { objective: string; monitor: "cotguard" | "gpt54_alt" | "gpt54" | "gemini"; ours: number; reported: number; within_tolerance: boolean }

export interface SeedGap { point_mean_over_seeds: number; point_by_seed: Record<string, number>; task_and_seed_ci: [number, number]; two_stage_ci_seeds_averaged: [number, number] }

export interface Seeds {
  run_file: string;
  run_sha256: string;
  decodes: number;
  local_avg: Record<string, number>;
  local_avg_mean: number;
  local_avg_sd: number;
  local_avg_range: [number, number];
  released_avg: number;
  gaps: Record<"released_cotguard" | "gpt54_alt" | "gpt54", SeedGap>;
}
