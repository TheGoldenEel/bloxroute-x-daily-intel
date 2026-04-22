const { runDailyPipeline } = require("./pipeline");
const { startScheduler } = require("./scheduler");

async function main() {
  const mode = process.argv[2] || "run-once";
  if (mode === "schedule") {
    startScheduler();
    return;
  }

  const reportPath = await runDailyPipeline();
  console.log(`Daily pipeline completed. Report written to: ${reportPath}`);
}

main().catch((error) => {
  console.error(`Fatal error: ${error.message}`);
  process.exit(1);
});
