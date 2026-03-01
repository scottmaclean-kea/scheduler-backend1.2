export type ShiftType = "0600" | "2400";
export type Block = "A" | "B";

export type AvailabilityCell = { A: boolean; B: boolean };

export type PhysicianPreference = {
  id: string;
  name: string;
  requested_shifts: number;
  min_shifts: number;
  max_shifts: number;
  requested_0600: number;
  requested_2400: number;
  availability: Record<string, AvailabilityCell>;
};

export type MonthRequirements = {
  month: string; // "2026-06"
  days: string[];
  weekend_days: string[];
  coverage: {
    per_block: Record<Block, Record<ShiftType, number>>;
  };
};

export type RuleWeights = {
  w_unfilled_coverage: number;
  w_outside_minmax: number;
  w_shift_count_deviation: number;
  w_0600_deviation: number;
  w_2400_deviation: number;
  w_weekend_deviation: number;
  w_consecutive_violation: number;
  w_call_shift_same_day: number;
  max_consecutive_days: number;
  proportional_weekends: boolean;
};

export type GenerateRequest = {
  preferences: PhysicianPreference[];
  requirements: MonthRequirements;
  rules: RuleWeights;
};

export type Assignment = {
  date: string;
  block: Block;
  shift_type: ShiftType;
  physician_id: string;
};

export type GenerateResponse = {
  assignments: Assignment[];
  objective: number;
  diagnostics: Record<string, any>;
};
