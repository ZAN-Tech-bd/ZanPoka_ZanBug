import { create } from 'zustand';

type Log = { lines: string[]; add: (line: string) => void };

export const useLog = create<Log>((set) => ({
  lines: [],
  add: (line) => set((s) => ({ lines: [line, ...s.lines].slice(0, 12) })),
}));
