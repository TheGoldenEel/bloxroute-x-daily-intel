THOUGHT_LEADERS = [
    "solana",
    "eden_",
    "HypoNyms",
    "Austin_Federa",
    "toly",
    "rajgokal",
    "MaxResnick",
]

COMPETITORS = [
    "jito_sol",
    "doublezero",
    "Helius",
    "rpcfast",
    "CorvusLabsio",
    "ERPCglobal",
    "temporal_xyz",
    "ShrederXyz",
]

TRACKED_ACCOUNTS = [
    {"handle": handle, "group": "thought_leader"} for handle in THOUGHT_LEADERS
] + [{"handle": handle, "group": "competitor"} for handle in COMPETITORS]
