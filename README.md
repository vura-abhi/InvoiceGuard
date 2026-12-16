InvoiceGuard – The Invoice That Almost Got Paid

Developer: Vura Abhi
Challenge: SmartDocs Associate Developer – Early Careers

Problem in My Words

The city council receives hundreds of supplier invoices every week. Manually entering invoice information is time-consuming and can result in incorrect amounts, missing information and duplicate payments.

I built InvoiceGuard to reduce manual data entry, detect potential invoice errors and help clerks make informed approval decisions.

Questions I Asked and Questions I Would Still Ask

Questions I would like to clarify with the council include:

- Is an invoice number unique for each supplier?
- What invoice formats and languages are commonly received?
- Is there an existing supplier database?
- What are the council's data privacy requirements?
- How should invoices with missing information be handled?

Further questions and assumptions are documented in "QUESTIONS_AND_ASSUMPTIONS.md".

Assumptions I Made

- Invoices are available in PDF, PNG or JPG format.
- Supplier name and invoice number identify potential duplicates.
- Subtotal plus tax should equal the total within a small rounding tolerance.
- Missing or inconsistent information requires human review.
- A human clerk must confirm extracted information before approval.

What I Built

InvoiceGuard is a web application that provides:

- AI-powered invoice extraction.
- Vendor, invoice number, date and currency extraction.
- Line item and total extraction.
- Required field validation.
- Amount and date verification.
- Duplicate invoice detection.
- Mandatory human confirmation.
- Approval history using SQLite.
- JSON and CSV exports.

Technology Stack

Technology| Purpose
Python| Application logic
Streamlit| Web interface
Google Gemini AI| Invoice extraction
Pandas| Structured data display
SQLite| Approval history
Python-dotenv| Environment configuration

How to Run

1. Create a virtual environment

python -m venv venv

2. Activate the environment on Windows

.\venv\Scripts\Activate.ps1

3. Install dependencies

python -m pip install -r requirements.txt

4. Configure the API key

Create a ".env" file in the project directory.

GEMINI_API_KEY=your_api_key_here

A valid Gemini API key with access to the configured model is required.

Never commit the actual API key to GitHub.

5. Start the application

python -m streamlit run app.py

Open "http://localhost:8501" in your browser.

How It Works

1. The clerk uploads an invoice.
2. Gemini AI extracts structured information.
3. Python validation rules check the extracted data.
4. SQLite approval history is checked for potential duplicates.
5. The application displays either Ready for Clerk Approval or Needs Human Review.
6. The clerk compares the extracted details with the original invoice.
7. Eligible invoices can be recorded in the approval history.

The application does not initiate payments.

How I Checked It Works

I tested the application using six synthetic invoices:

- Correct invoice.
- Duplicate invoice.
- Incorrect total.
- Missing invoice number.
- Messy scanned invoice.
- Invalid due date.

The application successfully detected duplicate invoices, incorrect totals and invalid date order.

After the tests, the approval history contained two approved invoices.

I also encountered a temporary extraction failure that resolved on retry. The exact cause was not confirmed.

Detailed observations are available in "VERIFICATION_LOG.md".

How I Used AI Tools

I used ChatGPT to assist with project planning, code generation, validation logic, debugging and documentation.

I used Gemini AI to extract structured information from invoices.

I configured and ran the application locally, performed invoice tests, checked approval history and worked through errors during development.

AI-generated code was used as part of the implementation, and I am responsible for understanding and verifying the submitted solution.

Known Limitations

- AI extraction may produce incorrect information.
- Poor-quality scanned invoices may require manual review.
- Duplicate detection may not identify different names for the same supplier.
- API quotas and availability may affect extraction.
- The application does not include user authentication.
- Approval history is stored in a local SQLite database.
- Real supplier invoices should not be processed through an external AI service without appropriate privacy approval.

What I Would Do Next With More Time

- Add authentication and role-based access.
- Integrate an official supplier database.
- Allow clerks to correct extracted information and revalidate invoices.
- Improve duplicate detection using supplier identifiers.
- Add automated regression tests.
- Improve handling of discounts, credit notes and complex tax calculations.
- Integrate with the council's accounting system.
- Improve security, privacy and audit logging.

## Demo Link

Watch the InvoiceGuard application demonstration:

[InvoiceGuard Demo Video](https://drive.google.com/file/d/1LBwEvFdpLqlJYkUrMPrBsomuLC30xAJ_/view?usp=sharing)

The video demonstrates invoice extraction, validation,
duplicate detection, human verification and approval history.
## AI Assistance Record

I used ChatGPT for application planning, code generation,
debugging, testing guidance and documentation.

[View AI Assistance Conversation](./AI_CONVERSATION.md)

This file contains selected and condensed exchanges
from 16 December 2026.