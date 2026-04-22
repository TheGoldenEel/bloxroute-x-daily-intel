const cron = require("node-cron");
const { config } = require("./config");
const { runDailyPipeline } = require("./pipeline");

function startScheduler() {
  const expression = `0 ${config.dailyRunHourUtc} * * *`;
  console.log(
    `Scheduler started. Daily run at ${String(config.dailyRunHourUtc).padStart(2, "0")}:00 ${config.timezone}.`
  );

  cron.schedule(
    expression,
    async () => {
      try {
        const reportPath = await runDailyPipeline();
        console.log(`Daily pipeline completed: ${reportPath}`);
      } catch (error) {
        console.error(`Daily pipeline failed: ${error.message}`);
      }
    },
    { timezone: config.timezone }
  );
}

module.exports = { startScheduler };
