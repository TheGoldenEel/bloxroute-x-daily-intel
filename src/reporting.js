const fs = require("fs");
const path = require("path");
const { config } = require("./config");

function renderMarkdownReport(reportDate, summary, insights, recommendations) {
  const lines = [
    `# bloXroute Daily X Intel - ${reportDate}`,
    "",
    "## What happened today",
    summary,
    "",
    "## Key insights",
    insights,
    "",
    "## Recommended bloXroute tweets"
  ];

  recommendations.forEach((rec, idx) => {
    lines.push(`${idx + 1}. ${rec.draftText}`);
    lines.push(`   - Rationale: ${rec.rationale}`);
    lines.push(`   - Score: ${rec.score}`);
  });

  lines.push("");
  lines.push(`_Generated at ${new Date().toISOString()}_`);
  return lines.join("\n");
}

function writeReportFile(reportDate, markdown) {
  fs.mkdirSync(config.outputDir, { recursive: true });
  const reportPath = path.join(config.outputDir, `daily_report_${reportDate}.md`);
  fs.writeFileSync(reportPath, markdown, "utf8");
  return reportPath;
}

module.exports = {
  renderMarkdownReport,
  writeReportFile
};
