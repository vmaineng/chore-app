export type Role = "admin" | "kid";
export type ChoreStatus = "pending" | "done" | "approved";

export interface User {
  id: string;
  family_id: string;
  name: string;
  role: Role;
}

export interface DevUser {
  id: string;
  name: string;
  role: Role;
  family_name: string;
}

export interface Chore {
  id: string;
  family_id: string;
  assigned_to: string;
  title: string;
  recurrence: "daily" | "weekly";
  weekday: number | null; // Monday = 0 ... Sunday = 6
  urgent: boolean;
  points: number;
}

export interface NewChore {
  assigned_to: string;
  title: string;
  recurrence: "daily" | "weekly";
  weekday: number | null;
  urgent: boolean;
  points: number;
}

export interface TodayChore {
  instance_id: string;
  definition_id: string;
  title: string;
  points: number;
  urgent: boolean;
  status: ChoreStatus;
  due_date: string;
}

export interface PrizeEarned {
  prize: string;
  required_points: number;
}

export interface Progress {
  kid_id: string;
  level: number;
  total_points: number;
  points_into_level: number;
  points_per_level: number;
  week_start: string;
  week_points: number;
  prizes_earned: PrizeEarned[];
}

export interface PrizeRule {
  id: string;
  required_points: number;
  prize: string;
  active: boolean;
}

export interface Approval {
  instance_id: string;
  kid_name: string;
  title: string;
  points: number;
  due_date: string;
}

// Same numbering as the backend (Python's date.weekday()).
export const WEEKDAYS = [
  "Monday",
  "Tuesday",
  "Wednesday",
  "Thursday",
  "Friday",
  "Saturday",
  "Sunday",
] as const;