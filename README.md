# ViralAPI Examples

OpenAI-compatible API examples for developers and small teams using **ViralAPI**.

ViralAPI helps developers, small teams, automation workflows, and API-heavy users access multiple LLM providers through an OpenAI-compatible interface. Typical use cases include Claude, GPT, Gemini, model fallback, cost-aware routing, and unified integration for production workloads.

- Website: <https://viralapi.ai>
- Documentation: <https://rcnh0cyauux7.feishu.cn/wiki/OskTwo9agi0g9tkZF6Gcxvqun6m>
- GitHub Pages docs: <https://sxl7530-hashs.github.io/viralapi-examples/>
- Business email: <miutayoung@gmail.com>
- Telegram: `viral_8866`
- WeChat: `viral_8866`

> This repository is intended for users with basic technical ability who can integrate APIs independently. It is not a no-code or beginner-only tutorial.

## Pricing groups

ViralAPI provides different groups for different usage priorities:

| Group | Positioning | Reference pricing |
| --- | --- | --- |
| Welfare group | Cost-sensitive testing and light workloads | Around **15% of official pricing** / 福利分组约官方 **1.5折** |
| Official-transfer group | Balance between cost and official-source routing | Around **60% of official pricing** / 官转分组约官方 **6折** |
| Stable official group | More stability-oriented production usage | Around **80% of official pricing** / 稳定官方分组约官方 **8折** |

Choose the group based on your budget, stability requirements, and expected request volume.

## Quick start

These examples assume an OpenAI-compatible API interface.

Set environment variables first:

```bash
export VIRALAPI_API_KEY="your_api_key_here"
export VIRALAPI_BASE_URL="https://your-viralapi-openai-compatible-endpoint/v1"
```

You can find the correct endpoint and API key in the ViralAPI website/dashboard or documentation.

## Business scenarios

- [LLM API FAQ, troubleshooting, launch evidence and rollback checklist (2026-12-27)](docs/2026-12-27-llm-api-faq-troubleshooting-launch-evidence.md)

- [Gemini loss-budget fallback: deadline, retry budget, circuit breaker, and idempotency (2026-11-11)](docs/2026-11-11-gemini-loss-budget-fallback.md)
- [LLM API cost routing by business scenario: budget admission, bounded fallback, and group selection (2026-10-02)](docs/2026-10-02-llm-api-cost-routing-business-scenarios.md)
- [Claude API cross-region OpenAI-compatible contract: timeout, fallback, cost routing, and rollback](docs/2026-09-28-claude-cross-region-openai-compatible-contract.md)
- [LLM API launch eligibility runbook: error classification, one fallback, idempotency, and controlled rollout](docs/2026-09-28-llm-api-launch-eligibility-runbook.md)
- [LLM API launch gate: FAQ, troubleshooting, and rollback-safe release checks (2026-11-08)](docs/2026-11-08-faq-troubleshooting-launch-gate.md)
- [Gemini production fallback: deadline, bounded retry, circuit breaker, and cost routing](docs/2026-09-09-gemini-fallback-timeout-retry-circuit-breaker.md)
- [Official API vs API gateway build-vs-buy decision for small teams (2026-09-12)](docs/2026-09-12-official-api-vs-gateway-build-buy.md)
- [Official API vs API gateway: small-team decision framework, routing, and operations (2026-09-26)](docs/2026-09-26-official-api-vs-gateway-small-team-decision.md)
- [LLM API budget guardrails and risk-aware cost routing](docs/2026-09-10-llm-api-budget-guardrail-cost-routing.md)
- [Claude API cross-region access and OpenAI-compatible production routing](docs/2026-09-07-claude-cross-region-openai-compatible-routing.md)
- [Content generation pipeline: batching, retry, rate limits, and cost control](docs/business-scenarios/content-generation-pipeline-cost-control.md)
- [Small-team multi-model API gateway architecture: tenant routing, fallback, and observability](docs/2026-08-18-small-team-multimodel-api-gateway-architecture.md)

## Examples

- [Offline LLM launch evidence probe: auth stop, bounded fallback, unknown write reconciliation](examples/python/launch_evidence_probe_2026_12_27.py)
- [Machine-readable launch routing and rollback policy](examples/config/llm-api-launch-policy-2026-12-27.json)

- [No-network Gemini loss-budget state machine](examples/python/gemini_loss_budget_state_machine.py)
- [Offline scenario cost-routing policy preview](examples/python/cost_routing_scenario_2026_10_02.py)
- [No-network LLM launch eligibility gate](examples/python/launch_eligibility_gate.py)
- [Gemini fallback, total deadline, retry, and circuit-breaker Python example](examples/python/gemini_fallback_circuit_breaker.py)
- [Official API vs gateway Python decision router](examples/python/official_api_vs_gateway_decision.py)
- [Python budget guardrail and cost router](examples/python/budget_guardrail_router.py)
- [curl example](examples/curl/chat-completions.sh)
- [Python example](examples/python/chat_completions.py)
- [Node.js example](examples/node/chat-completions.mjs)
- [Tenant route policy](examples/config/tenant-route-policy.yaml)

## curl

```bash
bash examples/curl/chat-completions.sh
```

## Python

```bash
python3 examples/python/chat_completions.py
```

## Node.js

```bash
node examples/node/chat-completions.mjs
```

## Integration notes

### Why use an OpenAI-compatible gateway?

For small teams, calling each model provider directly can create extra maintenance work:

- different SDKs and API formats;
- separate billing and usage tracking;
- model fallback and switching logic;
- unstable availability across regions or providers;
- harder cost control when workloads grow.

An OpenAI-compatible API gateway lets you keep one integration layer while switching models or groups behind the scenes.

### Suitable users

ViralAPI is more suitable for:

- developers and small teams with real API usage;
- AI product builders who need Claude/GPT/Gemini style model access;
- automation teams with recurring token consumption;
- users who understand API keys, request payloads, and basic troubleshooting;
- reseller/channel users with stable volume needs.

### Not ideal for

ViralAPI is not the best fit if you only want:

- a free unlimited trial;
- one-time casual chatbot usage;
- no-code help without basic API knowledge;
- high-risk or abusive workloads;
- support-heavy usage without the ability to self-debug basic integration issues.

## FAQ

### Is ViralAPI compatible with OpenAI SDKs?

ViralAPI is designed around OpenAI-compatible API usage. In most integrations, you set a custom `base_url` and API key, then keep the rest of your OpenAI-style request code similar.

### Can I use Claude, GPT, and Gemini through one integration?

That is the intended use case: one OpenAI-compatible integration layer, with different model or group choices depending on your account configuration.

### Which pricing group should I choose?

- Choose the welfare group if cost sensitivity is the main factor.
- Choose the official-transfer group if you want a balance between cost and official-source routing.
- Choose the stable official group if production stability matters more than the lowest cost.

### How do I contact ViralAPI for business cooperation?

Email: <miutayoung@gmail.com>  
Telegram: `viral_8866`  
WeChat: `viral_8866`

## License

MIT
