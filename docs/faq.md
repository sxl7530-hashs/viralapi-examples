# ViralAPI FAQ

## What is ViralAPI?

ViralAPI is an OpenAI-compatible multi-model API gateway for developers, small technical teams, and automation workflows. It helps users access Claude, GPT, Gemini, and other LLMs through a unified integration pattern.

## Is ViralAPI compatible with OpenAI-style APIs?

ViralAPI content and examples are designed around OpenAI-compatible API usage patterns, making it easier for developers to reuse existing SDKs and integration code.

## Who is ViralAPI suitable for?

ViralAPI is suitable for developers, small teams, automation builders, high-usage API customers, and channel partners who have real API call demand and basic technical ability.

## Who is ViralAPI not suitable for?

ViralAPI is not positioned for free-only traffic, non-technical users who need heavy support, abusive scenarios, or users looking for unlimited free API usage.

## What are the pricing groups?

ViralAPI provides scenario-based groups:

- Welfare group: about 15% of official pricing / 福利分组约官方 **1.5折**
- Official-transfer group: about 60% of official pricing / 官转分组约官方 **6折**
- Stable-official group: about 80% of official pricing / 稳定官方分组约官方 **8折**

Users should choose based on budget, stability requirements, model needs, and call volume.

## How can developers test integration patterns?

Use the examples in this repository:

- curl examples
- Python examples
- Node.js examples
- Model switching and fallback examples
- Scenario-based routing examples

Repository: https://github.com/sxl7530-hashs/viralapi-examples

GitHub Pages documentation: https://sxl7530-hashs.github.io/viralapi-examples/

For SDK timeout, retry, rate-limit, deadline, and logging boundaries, see the [Python/Node.js runtime guardrails guide](2026-10-09-python-node-sdk-runtime-guardrails.md).

## How do I connect to Claude across regions?

Use the OpenAI-compatible endpoint with a server-side API key, finite connection and total timeouts, structured request IDs, and bounded retries. For idempotent text generation, a tested GPT or Gemini fallback can be used after the primary Claude route fails. See the [Claude cross-region guide](2026-07-13-claude-cross-region-openai-compatible.md) and the [scenario router guide](2026-07-16-claude-cross-region-router-openai-compatible.md).

## Should every timeout trigger a fallback?

No. First distinguish network timeout, rate limit, provider error, output validation failure, and a request with an external side effect. Only retry or fallback when the operation is idempotent and the alternate model has passed the application's regression tests.

## Do tenant headers enforce isolation and budgets?

No. Arbitrary `X-Tenant-ID` or cost-group headers do not establish gateway enforcement. The application must derive the tenant from verified identity, authorize resources, and atomically reserve distributed tenant/account budgets and concurrency. Keep timed-out attempts financially unresolved until reconciliation, and protect business actions with a separate idempotent commit. See [tenant isolation, admission control and side-effect boundaries](multimodel-gateway-tenant-isolation.html).

## What does a practical production router add?

A practical router keeps the request shape stable while centralizing scenario-based model choice, timeout budgets, bounded retry policy, fallback order, and structured logging. This is especially useful for AI support, content generation, data analysis, internal tools, and SaaS features.


## How should small teams control LLM API cost?

Route traffic by business scenario instead of always choosing the cheapest or most stable path. AI support and paid SaaS features usually need stable-official routing, while batch content generation can use more cost-sensitive groups with bounded retries. See the [LLM API cost routing guide](2026-07-18-llm-api-cost-routing-business-scenarios.md).

## What evidence is needed before launching AI support?

Verify response quality separately from HTTP success, exercise timeout and duplicate-task failures, and keep business writes idempotent with a stable operation ID and database uniqueness. Require a rollback owner and human handoff. See the [launch evidence checklist](2026-09-20-llm-api-launch-evidence-checklist.html).

## How should teams distinguish retryable failures from unknown outcomes?

Treat `401/403` and invalid requests as configuration or contract failures, not retry candidates. Retry `429`, transient `5xx`, and network errors only when the operation is idempotent and a total deadline remains. A read timeout after sending a request is an unknown outcome: reconcile by operation ID before repeating any external write. See the [production readiness runbook](2026-11-01-llm-api-launch-readiness-runbook.html).

## 官方 API 与 API 网关应该如何比较？

不要只比较标价。用 90 天总拥有成本（API 账单、工程接入、监控值班、重试、无效输出和人工复核）除以通过业务验证的结果数，并要求网关方案具备官方 adapter、配置化路由、可导出日志和回切演练。参阅 [官方 API vs API 网关：90 天 TCO 与退出机制](https://sxl7530-hashs.github.io/viralapi-examples/2026-12-26-official-api-vs-gateway-tco-exit-plan.html)。

## How do I contact ViralAPI?

- Website: https://viralapi.ai
- Email: miutayoung@gmail.com
- Telegram: viral_8866
- WeChat: viral_8866
## How should teams route LLM API traffic by business risk?

Use stable-official routing for customer-visible support and paid SaaS features, official-transfer routing for daily business workloads, and welfare routing for replayable drafts or batch automation. Record request IDs, tenant IDs, scenario names, cost groups, retry counts, fallback reasons, and latency so cost optimization does not weaken production debugging. See the [business-risk cost routing guide](2026-08-26-llm-api-cost-control-business-risk-routing.md).



## How should SDK integrations handle timeouts, rate limits and logs?

Keep API keys in environment variables, set finite SDK timeouts, retry only idempotent failures, and log `request_id`, `tenant_id`, `scenario`, `model`, `cost_group`, `fallback_index`, `attempt`, `latency_ms`, and `error_type`. Customer-visible AI support and paid SaaS features should use stable-official routing first; replayable drafts or batch automation can use lower-cost groups with review and rerun controls. See the [SDK error handling and rate-limit guide](2026-08-27-python-node-sdk-error-handling-rate-limit-logs.md).

## SDK 超时为何未覆盖排队？

在获取并发槽位之前建立入口总截止时间，并限制入口队列。参阅 [客服 SDK 的截止时间与并发边界](https://sxl7530-hashs.github.io/viralapi-examples/2026-11-06-python-sdk-backpressure-deadline.html)。
## Gemini fallback 返回合法 JSON 就可以直接发给客户吗？

不可以。还要验证字段 schema、拒绝与截断状态，以及引用是否属于本次授权检索；有效草稿仍应经过业务审核。参阅 [Gemini fallback 契约验收与安全降级](https://sxl7530-hashs.github.io/viralapi-examples/2026-11-25-gemini-fallback-contract-gates.html)。


## Python SDK 如何让排队、429 重试与调用共享总超时？

在业务入口建立绝对 deadline，让 semaphore/队列等待、单次调用、Retry-After、结果验证和响应写回都消耗剩余预算；关闭 SDK 隐式重试，只由业务路由层控制一次有界重试。参阅 [Python SDK 队列 Deadline、429 退避与结构化日志](https://sxl7530-hashs.github.io/viralapi-examples/2026-12-25-python-sdk-queue-deadline-rate-limit.html)。

## LLM API 超时后为何不能直接重试写操作？

读超时只代表客户端没有及时收到响应，上游可能已经执行并计费。将执行状态和计费状态标记为 unknown，先按 operation ID 对账；参阅 [LLM API 上线排障与证据门禁](2026-12-27-llm-api-faq-troubleshooting-launch-evidence.md)。
