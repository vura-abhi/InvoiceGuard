InvoiceGuard – Verification Log

Testing Objective

To verify invoice extraction, validation, duplicate detection and clerk approval using six sample invoices.

Test Results

Test| Scenario| Observed Result
01| Correct invoice| Ready for Clerk Approval
02| Duplicate invoice| Duplicate detected and approval blocked
03| Incorrect total| Total mismatch detected and approval blocked
04| Missing invoice number| Test completed; exact warning to be confirmed
05| Messy scanned invoice| Approval recorded; field accuracy to be confirmed
06| Invalid due date| Incorrect date order detected and approval blocked

Issue Encountered

During Test 03, the application initially displayed an extraction failure. Extraction succeeded on a subsequent attempt. The exact cause was not confirmed.

Approval History Verification

After testing six invoices, the approval history contained exactly two approved invoices. The duplicate invoice was not approved.

Known Limitations

- AI extraction may occasionally fail or return incorrect information.
- Poor-quality scanned invoices may require manual review.
- Duplicate detection depends on supplier name and invoice number.
- Clerk verification is required before approval.
- The application records approvals but does not initiate payments.
## Additional Testing and Error Handling

During final testing, the Gemini API returned a
503 UNAVAILABLE error due to temporary high demand.

I investigated the issue by testing API connectivity
and temporarily displaying the detailed exception.

### Improvements Made

- Added automatic retries for temporary 503 errors.
- Added user-friendly API error messages.
- Corrected Python indentation issues.
- Prevented approval when extraction fails.

### Retesting

Invoice extraction resumed successfully after the
temporary service failure. Duplicate detection was
also verified again.

External AI service availability remains a limitation.
Automatic retries improve reliability but cannot
guarantee successful extraction during an outage.