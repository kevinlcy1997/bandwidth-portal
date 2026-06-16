import { createContext, useContext, useState, type ReactNode } from "react";
import { currentMonday, prevWeek, nextWeek } from "../lib/week";

interface WeekContextValue {
  weekOf: string;
  goToPrev: () => void;
  goToNext: () => void;
}

const WeekCtx = createContext<WeekContextValue | null>(null);

export function WeekProvider({ children }: { children: ReactNode }) {
  const [weekOf, setWeekOf] = useState(currentMonday);

  return (
    <WeekCtx.Provider
      value={{
        weekOf,
        goToPrev: () => setWeekOf((w) => prevWeek(w)),
        goToNext: () => setWeekOf((w) => nextWeek(w)),
      }}
    >
      {children}
    </WeekCtx.Provider>
  );
}

export function useWeek(): WeekContextValue {
  const ctx = useContext(WeekCtx);
  if (!ctx) throw new Error("useWeek must be used within <WeekProvider>");
  return ctx;
}
