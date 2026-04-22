const { TRACKED_ACCOUNTS } = require("./accounts");
const { fetchRecentTweets } = require("./xClient");
const { readDb, writeDb } = require("./storage");
const { analyzeTweets } = require("./analysis");
const { recommendTweets } = require("./recommendations");
const { renderMarkdownReport, writeReportFile } = require("./reporting");

function getReportDate() {
  return new Date().toISOString().slice(0, 10);
}

async function ingestTweets() {
  const db = readDb();
  const existingIds = new Set(db.tweets.map((tweet) => tweet.tweetId));
  const now = new Date();
  const minTs = now.getTime() - 24 * 60 * 60 * 1000;

  for (const account of TRACKED_ACCOUNTS) {
    try {
      const tweets = await fetchRecentTweets(account.handle, 24, 50);
      for (const tweet of tweets) {
        if (existingIds.has(tweet.id)) {
          continue;
        }
        db.tweets.push({
          tweetId: tweet.id,
          handle: account.handle,
          group: account.group,
          text: tweet.text || "",
          postedAt: tweet.created_at,
          metrics: tweet.public_metrics || {},
          ingestedAt: new Date().toISOString()
        });
      }
    } catch (error) {
      // Keep ingestion resilient per-account so one API failure does not halt the full run.
      console.warn(`Skipping @${account.handle}: ${error.message}`);
    }
  }

  db.tweets = db.tweets.filter((tweet) => new Date(tweet.postedAt).getTime() >= minTs);
  writeDb(db);
}

async function runDailyPipeline() {
  await ingestTweets();
  const db = readDb();
  const tweets = db.tweets;
  const reportDate = getReportDate();

  const analysis = await analyzeTweets(tweets);
  const recommendations = await recommendTweets(analysis.summary, analysis.insights, tweets);

  const markdown = renderMarkdownReport(
    reportDate,
    analysis.summary,
    analysis.insights,
    recommendations
  );
  const reportPath = writeReportFile(reportDate, markdown);

  db.dailyBriefs = db.dailyBriefs.filter((brief) => brief.reportDate !== reportDate);
  db.recommendations = db.recommendations.filter((rec) => rec.reportDate !== reportDate);

  db.dailyBriefs.push({
    reportDate,
    summary: analysis.summary,
    insights: analysis.insights,
    createdAt: new Date().toISOString()
  });

  recommendations.forEach((rec, idx) => {
    db.recommendations.push({
      reportDate,
      rank: idx + 1,
      draftText: rec.draftText,
      rationale: rec.rationale,
      score: Number(rec.score || 0),
      createdAt: new Date().toISOString()
    });
  });

  writeDb(db);
  return reportPath;
}

module.exports = {
  runDailyPipeline
};
