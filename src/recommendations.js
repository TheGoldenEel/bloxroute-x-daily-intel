const { config } = require("./config");

function fallbackRecommendations(insights) {
  return [
    {
      draftText:
        "Infra discussion today keeps coming back to speed and reliability. bloXroute helps teams improve transaction propagation without changing their core stack.",
      rationale: `Matches dominant narratives: ${insights}`,
      score: 0.72
    },
    {
      draftText:
        "Fast is useful, but predictable performance is strategic. bloXroute focuses on consistent low-latency infrastructure under real network load.",
      rationale: "Positioning aligned with infrastructure buyers.",
      score: 0.69
    },
    {
      draftText:
        "Across the ecosystem, builders are optimizing for throughput and resilience. Neutral middleware can help teams scale without lock-in.",
      rationale: "Bridges thought-leader and competitor narratives.",
      score: 0.66
    },
    {
      draftText:
        "When infra conversations get polarized, execution quality matters most. bloXroute is built for technical teams that care about measurable performance.",
      rationale: "Technical voice without competitor attacks.",
      score: 0.64
    },
    {
      draftText:
        "A lot of today’s discussion highlights infrastructure tradeoffs. We believe the next step is high-performance infra that works across participants.",
      rationale: "Neutral perspective suitable for bloXroute.",
      score: 0.62
    }
  ];
}

async function recommendTweets(summary, insights, tweets) {
  if (!config.openAiApiKey) {
    return fallbackRecommendations(insights);
  }

  const response = await fetch("https://api.openai.com/v1/chat/completions", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${config.openAiApiKey}`,
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      model: config.openAiModel,
      temperature: 0.4,
      response_format: { type: "json_object" },
      messages: [
        {
          role: "system",
          content:
            "You write concise, technical, credible X posts for bloXroute. Return strict JSON with key recommendations. Avoid unverifiable claims and avoid attacking competitors."
        },
        {
          role: "user",
          content: JSON.stringify({
            summary,
            insights,
            tweets: tweets.slice(0, 200),
            output: [
              {
                draftText: "string",
                rationale: "string",
                score: "number between 0 and 1"
              }
            ]
          })
        }
      ]
    })
  });

  if (!response.ok) {
    return fallbackRecommendations(insights);
  }

  const payload = await response.json();
  try {
    const parsed = JSON.parse(payload.choices?.[0]?.message?.content || "{}");
    const recs = Array.isArray(parsed.recommendations) ? parsed.recommendations.slice(0, 5) : [];
    if (!recs.length) {
      return fallbackRecommendations(insights);
    }
    return recs.map((rec) => ({
      draftText: rec.draftText || rec.draft_text || "",
      rationale: rec.rationale || "",
      score: Number(rec.score || 0)
    }));
  } catch (_) {
    return fallbackRecommendations(insights);
  }
}

module.exports = {
  recommendTweets
};
