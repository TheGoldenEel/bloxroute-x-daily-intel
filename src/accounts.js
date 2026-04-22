const THOUGHT_LEADERS = [
  "solana",
  "eden_",
  "HypoNyms",
  "Austin_Federa",
  "toly",
  "rajgokal",
  "MaxResnick"
];

const COMPETITORS = [
  "jito_sol",
  "doublezero",
  "Helius",
  "rpcfast",
  "CorvusLabsio",
  "ERPCglobal",
  "temporal_xyz",
  "ShrederXyz"
];

const TRACKED_ACCOUNTS = [
  ...THOUGHT_LEADERS.map((handle) => ({ handle, group: "thought_leader" })),
  ...COMPETITORS.map((handle) => ({ handle, group: "competitor" }))
];

module.exports = {
  THOUGHT_LEADERS,
  COMPETITORS,
  TRACKED_ACCOUNTS
};
