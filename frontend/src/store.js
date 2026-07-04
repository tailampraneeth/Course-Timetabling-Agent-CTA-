import { create } from "zustand";

export const useStore = create((set) => ({
  // allocation result from Stage 1
  allocation: null,
  setAllocation: (a) => set({ allocation: a }),

  // generate result from Stage 2
  result: null,
  setResult: (r) => set({ result: r }),

  // comparison results
  comparison: null,
  setComparison: (c) => set({ comparison: c }),

  // selected algorithm
  selectedAlgo: "astar",
  setSelectedAlgo: (a) => set({ selectedAlgo: a }),

  // selected sections filter (null = all)
  selectedSections: null,
  setSelectedSections: (s) => set({ selectedSections: s }),
}));
