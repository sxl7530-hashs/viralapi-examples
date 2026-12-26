#!/usr/bin/env node
/**
 * Compare official APIs with an OpenAI-compatible gateway using effective-result cost.
 * No network call or API key is required.
 */

const defaults = {
  requestsPerMonth: 300000,
  inputTokensPerRequest: 1800,
  outputTokensPerRequest: 450,
  officialInputPerMillion: 3,
  officialOutputPerMillion: 15,
  engineerHourlyCost: 220,
  officialOpsHours: 32,
  gatewayOpsHours: 10,
  officialSuccessRate: 0.985,
  gatewaySuccessRate: 0.975,
  officialReviewRate: 0.012,
  gatewayReviewRate: 0.018,
  reviewMinutes: 4,
  gatewayPriceFactor: 0.8,
};

function numberArg(name, fallback) {
  const flag = `--${name}=`;
  const raw = process.argv.slice(2).find((x) => x.startsWith(flag));
  if (!raw) return fallback;
  const value = Number(raw.slice(flag.length));
  if (!Number.isFinite(value) || value < 0) throw new Error(`invalid ${name}`);
  return value;
}

export function estimate(config) {
  const tokenCost = config.requestsPerMonth * (
    config.inputTokensPerRequest / 1e6 * config.officialInputPerMillion +
    config.outputTokensPerRequest / 1e6 * config.officialOutputPerMillion
  );

  function route(name, priceFactor, opsHours, successRate, reviewRate) {
    const apiCost = tokenCost * priceFactor;
    const opsCost = opsHours * config.engineerHourlyCost;
    const reviewCost = config.requestsPerMonth * reviewRate *
      (config.reviewMinutes / 60) * config.engineerHourlyCost;
    const validResults = config.requestsPerMonth * successRate;
    const monthlyCost = apiCost + opsCost + reviewCost;
    return {
      route: name,
      api_cost: round(apiCost),
      ops_cost: round(opsCost),
      review_cost: round(reviewCost),
      monthly_cost: round(monthlyCost),
      valid_results: Math.floor(validResults),
      cost_per_valid_result: round(monthlyCost / validResults, 4),
    };
  }

  return [
    route('official-multi-provider', 1, config.officialOpsHours,
      config.officialSuccessRate, config.officialReviewRate),
    route('openai-compatible-gateway', config.gatewayPriceFactor,
      config.gatewayOpsHours, config.gatewaySuccessRate, config.gatewayReviewRate),
  ];
}

function round(value, digits = 2) {
  const scale = 10 ** digits;
  return Math.round(value * scale) / scale;
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const config = { ...defaults };
  for (const key of Object.keys(config)) {
    config[key] = numberArg(key.replace(/[A-Z]/g, (m) => `-${m.toLowerCase()}`), config[key]);
  }
  const routes = estimate(config);
  console.log(JSON.stringify({ assumptions: config, routes }, null, 2));
  const winner = [...routes].sort((a, b) => a.cost_per_valid_result - b.cost_per_valid_result)[0];
  console.error(`Lowest modeled cost per valid result: ${winner.route}`);
}
