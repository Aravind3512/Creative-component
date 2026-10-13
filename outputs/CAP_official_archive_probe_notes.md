# Targeted public-archive probe for missing NWS CAP predecessors

Checked October 5, 2026 (America/Chicago), against the seven exact missing CAP
sender/identifier/sent tuples in
[CAP_saved_envelope_recovery_audit.json](CAP_saved_envelope_recovery_audit.json).
This was a read-only source check. No returned message bytes were saved and no
corpus count, link, or annotation was changed.

| Source and method | Seven missing identifiers | Control or limit |
| --- | --- | --- |
| NWS `GET https://api.weather.gov/alerts/{identifier}` with `Accept: application/cap+xml` | Seven HTTP 404 `application/problem+json` responses, each titled “Alert Does Not Exist.” | [NWS API documentation](https://www.weather.gov/documentation/services-web-api) says `/alerts` covers the past seven days; the target messages were issued September 21. |
| FEMA OpenFEMA `IpawsArchivedAlerts`, `$filter=startswith(identifier,'{identifier}')`, `$select=identifier,sender,sent`, `$top=5` | Seven HTTP 200 responses, each with an empty `IpawsArchivedAlerts` list. The prefix filter also includes any `.IPAWS`-suffixed variant. | A known NWS-origin `.IPAWS` identifier from a saved local FEMA envelope returned one record under the same prefix method. This validates the filter, not archive completeness for other records. |
| NCEI discovery | No self-service exact-CAP retrieval route was established in this probe. | NWS directs users to NCEI for the official CAP archive. NCEI's [SRRS catalog](https://www.ncei.noaa.gov/products/weather-climate-models/service-records-retention) describes historical NWS warning *text* products; text is not an exact CAP predecessor. |

The seven candidate indices were **1, 2, 5, 9, 10, 12, and 14**. The two direct
gaps remain at indices 2 and 12; the other five are older ancestors cited by
available parents. Each HTTP result was inspected by status and response type or
the returned record list. No matching CAP XML was returned, so no sender/time/ID
or byte-level validation could be performed. The FEMA result is a negative query
result as of this check, not proof that the alert was never issued or archived.

NWS [says to reach out to NCEI](https://www.weather.gov/documentation/services-web-api)
for an official CAP archive. We have not contacted NCEI: the user has not asked us
to send an external message. A future authorized archive request or another saved
source may still supply exact CAP bytes. Any later record must be parsed and matched
to the declared sender, identifier, and sent instant before joining the corpus; a
weather bulletin with similar content is insufficient.

**Next immediate step.** Freeze a conservative event-level development/test split
for the current saved corpus. Keep the broad six leakage groups intact, explicitly
mark all seven NWS pairs as incomplete context, and keep the two child-level direct
gaps visible. Treat all evaluation on this split as exploratory silver-label work,
not five verified complete chains or independent model accuracy.
