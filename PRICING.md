# Pricing

## Instructions

For video pricing check current 1080p standard generation pricing per second (USD/s, native audio enabled, no reference video).
Models to check: SeeDance-2.5, MAGI-2, Wan-3.0, Kling-3.0-Pro/Omni, Kling-4.0, PixVerse-C1.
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

## Video model pricing

Date: **2026-12-02**

| Provider | Billing | SeeDance-2.5 | MAGI-2 | Wan-3.0 | Kling-3.0-Pro/Omni | Kling-4.0 | PixVerse-C1 | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **[Fal.ai](https://fal.ai/docs/documentation/model-apis/pricing)** | Consumption | $1.164/s | N/A | $0.200/s | $0.168/s | $0.235/s | $0.120/s | - |
| **[Kie.ai](https://kie.ai/pricing)** | Consumption | $0.790/s | N/A | $0.160/s | $0.151/s | $0.213/s | N/A | - |
| **[VidLab.ai](https://docs.vidlab.ai/pricing)** | Consumption | $0.520/s | $0.075/s | $0.140/s | $0.140/s | $0.200/s | N/A | Kling 3.0 rate uses Omni. |
| **[Runware.ai](https://runware.ai/pricing)** | Consumption | $0.620/s | $0.080/s | $0.200/s | $0.168/s | $0.235/s | N/A | Standard rate; temporary discount ended. |
| **[LumaLabs.ai](https://lumalabs.ai/pricing)** | Subscription ($90/month) | $0.430/s | N/A | N/A | $0.110/s | $0.178/s | N/A | Rates converted using monthly Pro plan. |
| **[SeeAPI](https://www.seeapi.com/api-pricing/)** | Subscription ($99/month) | $1.099/s | $0.122/s | $0.245/s | N/A | $0.469/s | N/A | Rates converted using monthly Pro plan. |
| **[Higgsfield](https://higgsfield.ai/pricing)** | Subscription ($59/month) | $0.787/s | $0.123/s | $0.172/s | $0.123/s | $0.197/s | N/A | Kling 4.0 source rates conflict; table rate selected. |
| **[BytePlus](https://docs.byteplus.com/en/docs/modelark/model-pricing)** | Consumption | $0.569/s | N/A | N/A | N/A | N/A | N/A | - |
| **[PixVerse](https://docs.platform.pixverse.ai/pixverse-api-pricing-2394995m0)** | Consumption | N/A | N/A | N/A | N/A | N/A | $0.107/s | - |

Notes:
- Subscription rates are converted using the middle-tier monthly price.
- Prices are for 1080p resolution only; rates for 720p resolutions are not included in this table.
- For Kling-3.0, the listed rate may use Pro or Omni; other variants are excluded.
