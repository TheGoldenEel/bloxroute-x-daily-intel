const path = require("path");
const dotenv = require("dotenv");

dotenv.config();

const config = {
  xBearerToken: process.env.X_BEARER_TOKEN || "",
  openAiApiKey: process.env.OPENAI_API_KEY || "",
  openAiModel: process.env.OPENAI_MODEL || "gpt-4o-mini",
  timezone: process.env.TIMEZONE || "UTC",
  dailyRunHourUtc: Number(process.env.DAILY_RUN_HOUR_UTC || "8"),
  dataDir: process.env.DATA_DIR || path.join(process.cwd(), "data"),
  outputDir: process.env.OUTPUT_DIR || path.join(process.cwd(), "outputs")
};

module.exports = { config };
