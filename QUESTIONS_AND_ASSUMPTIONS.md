InvoiceGuard – Questions & Assumptions

Developer: Vura Abhi

Problem Understanding

The city council receives hundreds of supplier invoices every week. Manually entering invoice details takes time and can lead to errors, including duplicate payments.

My goal is to reduce manual data entry, identify potential errors and help clerks make informed approval decisions.

Questions I Would Ask the Council

1. What invoice formats and languages are commonly received?
2. Is the invoice number unique for each supplier?
3. Is there an existing supplier database or accounting system?
4. How should invoices with missing or unreadable information be handled?
5. Are there specific tax rules or acceptable rounding differences?
6. What are the data privacy requirements for processing invoices using external AI services?
7. Who has the authority to approve invoices?

Assumptions Made

- Invoices are provided as PDF, PNG or JPG files.
- Supplier name and invoice number together identify potential duplicates.
- Invoice amounts are expected to be non-negative.
- The subtotal plus tax should equal the total, allowing a small rounding difference.
- Missing required information requires human review.
- The due date should not be earlier than the invoice date.
- A clerk must compare extracted information with the original invoice before approval.
- SQLite is sufficient for storing approval history in this prototype.
- Synthetic invoices are used for testing to avoid exposing confidential supplier information.

Design Decisions

- Gemini AI is used to extract structured invoice information.
- Python validation rules are used to detect inconsistencies.
- Duplicate detection checks previously approved invoices.
- Streamlit provides a simple interface for clerks.
- Invoices with detected issues cannot be approved through the application.
- The final approval decision remains with a human clerk.

Scope and Limitations

This application is a prototype for invoice verification and approval recording, not a complete accounting or payment system.

It does not initiate payments, verify supplier bank accounts or guarantee invoice authenticity. Production use would require authentication, stronger supplier identification, secure data storage and integration with the council's existing systems.