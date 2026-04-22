const { config } = require("./config");

const TOPIC_HINTS = {
  latency: ["latency", "speed", "faster", "ms"],
  mev: ["mev", "sandwich", "frontrun", "orderflow"],
  validators: ["validator", "stake", "epoch"],
  rpc: ["rpc", "endpoint", "throughput"],
  reliability: ["reliability", "uptime", "downtime", "outage"]
};

function topicCounts(tweets) {
  const counts = {};
  for (const tweet of tweets) {
    const text = (tweet.text || "").toLowerCase();
    for (const [topic, words] of Object.entries(TOPIC_HINTS)) {
      if (words.some((word) => text.includes(word))) {
        counts[topic] = (counts[topic] || 0) + 1;
      }
    }
  }
  return counts;
}

function fallbackAnalyze(tweets) {
  if (!tweets.length) {
    return {
      summary: "No tweets were captured in the last 24 hours.",
      insights: "No meaningful narratives detected today."
    };
  }

  const byGroup = tweets.reduce(
    (acc, tweet) => {
      acc[tweet.group] = (acc[tweet.group] || 0) + 1;
      return acc;
    },
    { thought_leader: 0, competitor: 0 }
  );

  const topThemes = Object.entries(topicCounts(tweets))
    .sort((a, b) => b[1] - a[1])
    .slice(0, 5)
    .map(([topic, count]) => `${topic} (${count})`)
    .join(", ");

  return {
    summary: `Captured ${tweets.length} tweets in the last 24 hours (${byGroup.thought_leader} thought leaders, ${byGroup.competitor} competitors).`,
    insights: `Most discussed themes by keyword frequency: ${topThemes || "none detected"}.`
  };
}

async function analyzeTweets(tweets) {
  if (!config.openAiApiKey) {
    return fallbackAnalyze(tweets);
  }

  const response = await fetch("https://api.openai.com/v1/chat/completions", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${config.openAiApiKey}`,
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      model: config.openAiModel,
      temperature: 0.2,
      response_format: { type: "json_object" },
      messages: [
        {
          role: "system",
          content:
            "You are a crypto infra analyst. Return strict JSON with keys summary and insights. Be factual and concise."
        },
        {
          role: "user",
          content: JSON.stringify({ tweets: tweets.slice(0, 300) })
        }
      ]
    })
  });

  if (!response.ok) {
    return fallbackAnalyze(tweets);
  }

  const payload = await response.json();
  try {
    const parsed = JSON.parse(payload.choices?.[0]?.message?.content || "{}");
    if (parsed.summary && parsed.insights) {
      return parsed;
    }
  } catch (_) {}
  return fallbackAnalyze(tweets);
}

module.exports = {
  analyzeTweets
};
