# Name check sample

This reproducible snapshot checks the public example **Firefox**. Each row in [the report](firefox.json) includes a source URL and UTC timestamp. The US storefronts and Canadian trademark records were checked on December 3, 2026.

| Search | Finding |
| --- | --- |
| firefox.com | The .com registry returned a matching domain record. [Verisign RDAP](https://rdap.verisign.com/com/v1/domain/firefox.com) |
| Social handles | GitHub and Instagram identified the exact handle. TikTok returned a page without a verifiable profile identity, so its result is unconfirmed. [GitHub](https://github.com/Firefox) · [Instagram](https://www.instagram.com/firefox/) |
| US App Store | The query returned 39 results. Two titles contained the word Firefox. Neither was exactly “Firefox.” [Apple search](https://itunes.apple.com/search?term=firefox&entity=software&country=us&limit=50) |
| US Google Play | The known browser package is titled “Firefox Fast & Private Browser.” The demo checks one package, so this row does not measure the rest of the store. [Google Play](https://play.google.com/store/apps/details?id=org.mozilla.firefox&hl=en&gl=US) |
| Canadian trademarks | CIPO returned 15 hits, including nine exact names. Five of the nine had registered status. For example, TMA810381 covers classes 9 and 38. The report includes the application and registration numbers and status for each record where issued. [CIPO record](https://ised-isde.canada.ca/cipo/trademark-search/1475278?lang=eng) |

Trademark findings are a starting point for research. Consult a qualified adviser for legal clearance. A registry miss or an inaccessible profile cannot establish that a name can be registered.

## Reproduce

Run `python check.py firefox --play-id org.mozilla.firefox` with Python 3.10 or newer. No API key or paid service is required. The US Apple query retrieves up to 50 results. The Canadian query retrieves up to 100 and reports the total. The script visits the public record for each Canadian hit to read its registration number and current status. All lookups are read-only.
