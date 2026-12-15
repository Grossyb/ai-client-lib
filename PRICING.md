# Pricing

## Instructions

For video pricing check current 1080p standard generation pricing per second (USD/s, native audio enabled, no reference video).
Models to check: SeeDance-2.5, MAGI-2, Wan-3.0, Kling-3.0-Pro/Omni, Kling-4.0, PixVerse-C1, HappyWan, PixVerse-V7, Kling-4.5.
For Kling-3.0, use the Pro or Omni variant available from each provider.
Providers list with starting point for pricing is in the table.

Output format and strict constraints:
- Return only a Markdown table with provider names linked to their pricing page, a Billing column, model columns in the exact order above, and a Notes column at the end.
- Put Billing after Provider. Use "Consumption" or "Subscription ($X/month)" with the middle-tier monthly price.
- Keep Notes short and include only important pricing caveats.
- Show only 1080p USD/s rates in model columns (or N/A if unavailable or no public 1080p USD/s rate).
- Do not mention credits, non-1080p resolutions, other model variants/tiers (such as Prime, Boost, or silent/no-audio), or add extra commentary outside the table.
- If a model has multiple pricing options, focus on image-to-video.
- If a provider has different subscription tiers, use middle-tier pricing.
- For HappyWan, use the standard model, not HappyWan Prime.

## Video model pricing

Date: **2026-12-15**

| Provider | Billing | SeeDance-2.5 | MAGI-2 | Wan-3.0 | Kling-3.0-Pro/Omni | Kling-4.0 | PixVerse-C1 | HappyWan | PixVerse-V7 | Kling-4.5 | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **[Fal.ai](https://fal.ai/docs/documentation/model-apis/pricing)** | Consumption | $1.164/s | $0.100/s | $0.200/s | $0.168/s | $0.235/s | $0.120/s | $0.100/s | $0.142/s | $0.197/s | HappyWan 50% offer (list $0.200/s); Kling 4.5 is Preview. |
| **[Kie.ai](https://kie.ai/pricing)** | Consumption | $0.790/s | N/A | $0.160/s | $0.151/s | $0.2125/s | N/A | $0.200/s | $0.142/s | N/A | - |
| **[VidLab.ai](https://docs.vidlab.ai/pricing)** | Consumption | $0.520/s | $0.075/s | $0.140/s | N/A | $0.200/s | N/A | $0.100/s | N/A | N/A | HappyWan is listed as Wan 4 Preview. |
| **[Runware.ai](https://runware.ai/pricing)** | Consumption | $0.620/s | $0.080/s | $0.060/s | $0.168/s | $0.235/s | N/A | $0.200/s | $0.140/s | $0.197/s | Wan 3.0 has a 70% offer (list $0.200/s); Kling 4.5 Preview is 20% off (list $0.246/s). |
| **[LumaLabs.ai](https://lumalabs.ai/pricing)** | Subscription ($90/month) | $0.430/s | N/A | N/A | $0.110/s | $0.178/s | N/A | N/A | N/A | N/A | Rates converted using monthly Pro plan. |
| **[SeeAPI](https://www.seeapi.com/api-pricing/)** | Subscription ($99/month) | $1.099/s | $0.141/s | $0.245/s | N/A | $0.296/s | N/A | N/A | N/A | N/A | Pro conversion uses 19,000 monthly credits. |
| **[Higgsfield](https://higgsfield.ai/pricing)** | Subscription ($59/month) | $0.787/s | $0.123/s | $0.172/s | $0.123/s | $0.197/s | N/A | $0.332/s | N/A | $0.123/s | Plus-plan conversion; HappyWan has limited free generations. |
| **[BytePlus](https://docs.byteplus.com/en/docs/modelark/model-pricing)** | Consumption | $0.569/s | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | - |
| **[PixVerse](https://docs.platform.pixverse.ai/pixverse-api-pricing-2394995m0)** | Consumption | N/A | N/A | N/A | N/A | N/A | $0.107/s | N/A | $0.142/s | N/A | - |

Notes:
- Subscription rates are converted using the middle-tier monthly price.
- Check model availability separately from pricing; use N/A when a provider does not offer a model or has no verifiable public 1080p USD/s rate.
- Prices are for 1080p resolution only; rates for 720p resolutions are not included in this table.
- For Kling-3.0, the listed rate may use Pro or Omni; other variants are excluded.

## Maintainer notes: refreshing prices on demand

- Start with each provider's linked pricing page; use a web search only to find the relevant page or model endpoint, then verify the rate on the provider's source.
- Compare the same basis: 1080p, standard model tier, per generated second, image-to-video when multiple modes are priced, with native audio enabled and no reference video.
- Record only the public USD/s rate. For subscriptions, use the middle-tier monthly price and calculate the effective rate from its included generation allowance; mark N/A if no public 1080p rate can be verified.
- Check whether a listed rate is a temporary promotion. Use the live rate and put the offer's expiry and standard price in Notes; remove or update the caveat after it expires.
- Update the table's date only after checking all listed rates. If only adding or refreshing selected models, say so next to the date and leave the unchecked prices unchanged.

## Exact provider pages to check

Use these official pages for model availability and pricing. Prefer the model-specific page when present; use the provider's pricing/catalog page to check for additions or removals.

| Provider | Pages |
| --- | --- |
| Fal.ai | [Model API pricing](https://fal.ai/pricing); [Seedance 2.5](https://fal.ai/models/bytedance/seedance-2.5/image-to-video/llms.txt), [MAGI-2](https://fal.ai/models/sand-ai/magi-2/image-to-video/llms.txt), [Wan 3.0](https://fal.ai/models/alibaba/wan-3.0/image-to-video/llms.txt), [Kling 3.0 Pro](https://fal.ai/models/fal-ai/kling-video/v3/pro/image-to-video/llms.txt), [Kling 4.0](https://fal.ai/models/kling/v4/image-to-video/llms.txt), [PixVerse C1](https://fal.ai/models/fal-ai/pixverse/c1/image-to-video/llms.txt), [HappyWan](https://fal.ai/models/alibaba/happy-wan/image-to-video/llms.txt), [PixVerse V7](https://fal.ai/models/pixverse/v7/image-to-video/llms.txt), [Kling 4.5 Preview](https://fal.ai/models/kling/v4.5-preview/image-to-video/llms.txt). |
| Kie.ai | [Pricing catalog](https://kie.ai/pricing); [Seedance 2.5](https://kie.ai/seedance-2-5), [Wan 3.0](https://kie.ai/wan3.0-video), [Kling 3.0](https://kie.ai/kling-3-0), [Kling 4.0](https://kie.ai/kling-4-0), [HappyWan](https://kie.ai/happywan), [PixVerse V7](https://kie.ai/pixverse-v7). |
| VidLab.ai | [Pricing](https://docs.vidlab.ai/pricing); [Seedance 2.5](https://docs.vidlab.ai/models/seedance-2.5), [MAGI-2](https://docs.vidlab.ai/models/magi-2), [Wan 3.0](https://docs.vidlab.ai/models/wan-3.0), [Kling 4.0](https://docs.vidlab.ai/models/kling-4.0), [HappyWan listing](https://docs.vidlab.ai/models/wan-4-preview). |
| Runware.ai | [Pricing](https://runware.ai/pricing), [model catalog](https://runware.ai/models); [Seedance 2.5](https://runware.ai/models/bytedance-seedance-2-5), [Wan 3.0](https://runware.ai/wan-3-0), [Kling 4.0](https://runware.ai/models/klingai-video-4-0), [HappyWan](https://runware.ai/wan-4-0), [PixVerse V7 pricing](https://runware.ai/docs/models/pixverse-v7/schema.json), [Kling 4.5 Preview](https://runware.ai/kling-4-5-preview). |
| LumaLabs.ai | [Plans, model availability, and generation costs](https://lumalabs.ai/pricing). |
| SeeAPI | [Billing and plan allowances](https://www.seeapi.com/billing/), [model catalog](https://www.seeapi.com/models/); [Seedance 2.5](https://www.seeapi.com/docs/seedance-2-5/image-to-video/), [MAGI-2](https://www.seeapi.com/docs/magi-2/reference-to-video/), [Wan 3.0](https://www.seeapi.com/docs/wan-3-0/image-to-video/), [Kling 4.0](https://www.seeapi.com/docs/kling-4-0/image-to-video/). |
| Higgsfield | [Pricing](https://higgsfield.ai/pricing), [pricing details](https://higgsfield.ai/pricing.md), [Kling 4.5 pricing](https://higgsfield.ai/blog/kling-4-5-on-higgsfield). |
| BytePlus | [ModelArk pricing](https://docs.byteplus.com/en/docs/ModelArk/model-pricing), [model catalog](https://docs.byteplus.com/en/docs/ModelArk/model-list). |
| PixVerse | [API pricing, including C1](https://docs.platform.pixverse.ai/pixverse-api-pricing-2394995m0). |
