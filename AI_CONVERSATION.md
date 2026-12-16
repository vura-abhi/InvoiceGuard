AI Assistance Conversation – InvoiceGuard

Developer: Vura Abhi
Date: 16 December 2026
Challenge: The Invoice That Almost Got Paid
AI Tool: ChatGPT

Purpose of this document

This document contains selected and condensed exchanges from my AI-assisted development conversation on 16 December 2026. It is not a complete verbatim transcript. Lengthy code blocks, unrelated conversations and sensitive information have been omitted.

1. Understanding the problem

Discussion: Building an application to help city council staff process supplier invoices and prevent duplicate approvals.

ChatGPT guidance (summarized):

The application should allow users to upload PDF or scanned invoices, extract important information using AI, perform validation checks and identify potential duplicate invoices.

The final approval decision should remain with the human clerk rather than the AI model.

2. Application architecture

ChatGPT guidance (summarized):

Separate the application into individual Python modules:

- "app.py" – Streamlit user interface.
- "extractor.py" – Gemini AI invoice extraction.
- "validator.py" – Invoice validation rules.
- "database.py" – SQLite storage and duplicate detection.
- "test_api.py" – API connectivity testing.

This separation makes the application easier to understand, maintain and debug.

ChatGPT assisted with generating the implementation code for these modules.

3. Invoice extraction

Discussion: Extracting structured information from PDFs and scanned invoices.

ChatGPT guidance (summarized):

Use Gemini AI to extract vendor name, invoice number, invoice date, due date, currency, line items, subtotal, tax and total.

Return the extracted information in JSON format. Missing or unreadable values should not be invented.

Store the API key in an environment file and exclude it from GitHub.

4. Invoice validation and duplicate detection

ChatGPT guidance (summarized):

Use Python validation rules to check:

- Required invoice fields.
- Invoice and due dates.
- Subtotal, tax and total calculations.
- Line-item calculations.
- Extraction warnings.
- Previously approved invoices.

Use normalized vendor names and invoice numbers to identify potential duplicate invoices.

An invoice that passes automated checks should still require human confirmation before approval.

5. Testing strategy

Discussion: Testing the application using six synthetic invoices.

ChatGPT guidance (summarized):

Test the following scenarios:

1. Correct invoice.
2. Duplicate invoice.
3. Incorrect total amount.
4. Missing invoice number.
5. Messy scanned invoice.
6. Invalid due date.

Compare extracted information against the original invoice and document actual results in the verification log.

6. API connectivity testing

User:

InvoiceGuard AI is working successfully.

ChatGPT:

This confirms that basic Gemini API access is working. However, the text-based API test does not guarantee that PDF extraction is working.

7. Investigating extraction failures

User:

New same error extraction failed. Check API access.

ChatGPT guidance (summarized):

The application was hiding the technical exception behind a general error message.

Temporarily change the exception handler to display the detailed error locally:

except Exception as e:
    st.exception(e)

The detailed error should only be used for local debugging.

8. Identifying the API server error

User (excerpt):

ServerError: 503 UNAVAILABLE.

This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.

ChatGPT guidance (summarized):

The reported error indicates temporary server overload.

Improve error handling so that the clerk receives a clear message instead of a technical traceback.

9. Correcting Python indentation and improving reliability

Discussion: An indentation error occurred while updating the exception handler.

ChatGPT guidance (summarized):

The exception block must align with its corresponding try statement.

ChatGPT provided a complete replacement for "app.py" containing automatic retries for temporary 503 errors and user-friendly messages for API failures.

The retry function was:

def extract_with_retry(file_bytes, mime_type):
    max_attempts = 3

    for attempt in range(max_attempts):
        try:
            return extract_invoice(file_bytes, mime_type)

        except Exception as e:
            error_code = getattr(e, "code", None)

            if error_code == 503 and attempt < max_attempts - 1:
                time.sleep(5 * (attempt + 1))
            else:
                raise

Automatic retries improve reliability but do not guarantee external AI service availability.

10. Understanding duplicate detection

User:

In first one it's all correct means why it shows needs human review in verification results?

ChatGPT:

Even a completely correct invoice must be blocked if it has already been approved. This prevents paying the same invoice twice.

Discussion outcome:

The correct invoice was flagged because its vendor name and invoice number matched an existing approval record.

11. Recurring API failure

User (excerpt):

In a uploading second one extraction failed. Check API access quota and file format then try again.

ChatGPT guidance (summarized):

Repeatedly restarting the application does not permanently resolve an external service reliability problem.

Further investigation of the extraction module and an alternative supported AI model could improve reliability.

This remained a limitation of the prototype. A fallback model was discussed but was not confirmed as implemented.

12. GitHub and documentation

ChatGPT guidance (summarized):

Upload the project source code and documentation to GitHub.

Include:

- README with setup instructions.
- Questions and assumptions.
- Verification log.
- Synthetic test invoices.
- Demo video link.
- AI assistance record.

Exclude API credentials, virtual environments and local database files.

13. Demonstration preparation

ChatGPT guidance (summarized):

Record a short demonstration showing invoice extraction, validation, duplicate detection, human confirmation and approval history.

A local demonstration was recommended because the prototype does not include authentication and uses a local SQLite database.

14. My contribution and responsibility

I used ChatGPT extensively for application planning, implementation code generation, debugging, testing guidance and documentation.

I configured the development environment, integrated the API, ran the application locally, uploaded test invoices, investigated errors, checked application outputs and prepared the project demonstration.

The application uses AI for extraction, while validation rules and human confirmation control approval decisions.

I understand that AI-generated code can contain mistakes and that I am responsible for reviewing, testing and explaining the submitted implementation.

15. Remaining limitations

- AI extraction may produce incorrect information.
- Poor-quality scans require careful human verification.
- External API failures can interrupt extraction.
- Duplicate detection may not recognize supplier aliases.
- Authentication and production-grade security are not implemented.
- The application records approvals but does not initiate payments.

---

End of selected AI assistance conversation record.