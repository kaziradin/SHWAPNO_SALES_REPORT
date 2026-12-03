import archived from "@/data/archive/index.json";
import type { DailyData, DailyDetailData, OutletCatData, StoresData } from "./types";

/** A frozen month: its data is in data/archive/<month>/ and never changes. */
export type ArchivedMonth = { month: string; asOf: string; periodLabel: string };
export const ARCHIVED: ArchivedMonth[] = archived;

/** The month shown: null is the current month (data/), otherwise a frozen month such as "2026-11". */
export type MonthKey = string | null;

type Files = { daily: DailyData; "daily-detail": DailyDetailData; stores: StoresData; "outlet-cat": OutletCatData };

/** Loads one data file of a month. A frozen month's files are separate chunks, fetched only when that month is chosen. */
export function loadMonthFile<K extends keyof Files>(month: MonthKey, file: K): Promise<Files[K]> {
  const pick = (m: { default: unknown }) => m.default as Files[K];
  if (month) return import(`@/data/archive/${month}/${file}.json`).then(pick);
  switch (file) {
    case "daily": return import("@/data/daily.json").then(pick);
    case "daily-detail": return import("@/data/daily-detail.json").then(pick);
    case "stores": return import("@/data/stores.json").then(pick);
    default: return import("@/data/outlet-cat.json").then(pick);
  }
}
