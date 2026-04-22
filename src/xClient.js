const { config } = require("./config");

const BASE_URL = "https://api.x.com/2/tweets/search/recent";

async function fetchRecentTweets(handle, lookbackHours = 24, maxResults = 50) {
  if (!config.xBearerToken) {
    return [];
  }

  const startTime = new Date(Date.now() - lookbackHours * 60 * 60 * 1000).toISOString();
  const query = `from:${handle} -is:retweet`;
  const url = new URL(BASE_URL);
  url.searchParams.set("query", query);
  url.searchParams.set("start_time", startTime);
  url.searchParams.set("max_results", String(Math.min(maxResults, 100)));
  url.searchParams.set("tweet.fields", "created_at,public_metrics");

  const response = await fetch(url, {
    headers: {
      Authorization: `Bearer ${config.xBearerToken}`
    }
  });

  if (!response.ok) {
    throw new Error(`X API error for @${handle}: ${response.status}`);
  }

  const payload = await response.json();
  return payload.data || [];
}

module.exports = {
  fetchRecentTweets
};
