import streamlit as st
import pandas as pd
import hashlib
import json
import time

from extractor import extract_invoice
from validator import validate_invoice
from database import (
    init_db,
    check_duplicate,
    save_invoice,
    get_invoice_history
)

st.set_page_config(
    page_title="InvoiceGuard",
    page_icon="🛡️",
    layout="wide"
)

init_db()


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


st.title("🛡️ InvoiceGuard")
st.subheader("AI-Powered Invoice Verification")

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Go to",
    ["Upload Invoice", "Approval History", "About"]
)

st.sidebar.divider()
st.sidebar.info(
    "Extract. Verify. Review. Approve safely."
)

if page == "Upload Invoice":

    st.header("Upload Invoice")

    st.write(
        "Upload a supplier invoice to extract its details "
        "and check for potential errors or duplicates."
    )

    uploaded_file = st.file_uploader(
        "Choose a PDF or scanned invoice",
        type=["pdf", "png", "jpg", "jpeg"]
    )

    if uploaded_file is not None:

        file_bytes = uploaded_file.getvalue()
        file_hash = hashlib.sha256(file_bytes).hexdigest()

        if st.session_state.get("file_hash") != file_hash:
            st.session_state.pop("invoice", None)
            st.session_state.pop(
                f"confirm_{file_hash}", None
            )
            st.session_state["file_hash"] = file_hash

        if len(file_bytes) > 10 * 1024 * 1024:
            st.error("Please upload a file smaller than 10 MB.")
            st.stop()

        if not file_bytes:
            st.error("The uploaded file is empty.")
            st.stop()

        st.success(f"Uploaded: {uploaded_file.name}")

        st.subheader("Original Invoice")

        if uploaded_file.type.startswith("image/"):
            st.image(file_bytes, width="stretch")
        else:
            st.download_button(
                "View original PDF",
                data=file_bytes,
                file_name=uploaded_file.name,
                mime="application/pdf"
            )

        if st.button(
            "Extract Invoice",
            type="primary"
        ):

            st.session_state.pop("invoice", None)

            st.session_state.pop(
                f"confirm_{file_hash}", None
            )

            with st.spinner(
                "Extracting invoice details using AI. "
                "Please wait..."
            ):
                try:
                    invoice = extract_with_retry(
                        file_bytes,
                        uploaded_file.type
                    )

                    st.session_state["invoice"] = invoice

                    st.success(
                        "Invoice details extracted successfully."
                    )

                except Exception as e:

                    error_code = getattr(e, "code", None)

                    if error_code == 503:
                        st.warning(
                            "The AI service is temporarily busy. "
                            "Automatic retries were unsuccessful. "
                            "Please wait a moment and try again."
                        )

                    elif error_code == 429:
                        st.warning(
                            "The AI service rate or quota limit "
                            "has been reached. Please check your "
                            "API quota and try again later."
                        )

                    elif error_code == 403:
                        st.error(
                            "API access denied. Please check "
                            "your Gemini API permissions."
                        )

                    elif error_code == 404:
                        st.error(
                            "The selected AI model is unavailable. "
                            "Please check the model configuration."
                        )

                    else:
                        st.error(
                            "Extraction failed. Check API access, "
                            "quota and file format, then try again."
                        )

        invoice = st.session_state.get("invoice")

        if invoice is not None:

            st.divider()
            st.header("Extracted Invoice Details")

            col1, col2 = st.columns(2)

            with col1:

                st.write(
                    "**Vendor Name:**",
                    invoice.get("vendor_name") or "Missing"
                )

                st.write(
                    "**Invoice Number:**",
                    invoice.get("invoice_number") or "Missing"
                )

                st.write(
                    "**Currency:**",
                    invoice.get("currency") or "Missing"
                )

            with col2:

                st.write(
                    "**Invoice Date:**",
                    invoice.get("invoice_date") or "Missing"
                )

                st.write(
                    "**Due Date:**",
                    invoice.get("due_date") or "Missing"
                )

            st.subheader("Line Items")

            line_items = invoice.get("line_items")

            if (
                isinstance(line_items, list)
                and line_items
                and all(
                    isinstance(item, dict)
                    for item in line_items
                )
            ):

                df = pd.DataFrame(line_items)

                st.dataframe(
                    df,
                    width="stretch",
                    hide_index=True
                )

            else:
                st.warning("No valid line items extracted.")

            st.subheader("Invoice Totals")

            currency = invoice.get("currency") or ""

            def format_amount(value):
                if value is None:
                    return "Missing"

                try:
                    return f"{currency} {float(value):,.2f}"

                except (ValueError, TypeError):
                    return "Invalid"

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Subtotal",
                format_amount(invoice.get("subtotal"))
            )

            col2.metric(
                "Tax",
                format_amount(invoice.get("tax"))
            )

            col3.metric(
                "Total",
                format_amount(invoice.get("total"))
            )

            st.divider()
            st.header("Verification Results")

            validation = validate_invoice(invoice)

            issues = list(validation["issues"])

            if check_duplicate(invoice):
                issues.append(
                    "Potential duplicate invoice: this vendor "
                    "and invoice number already exist in "
                    "the approval history."
                )

            if issues:

                st.error("⚠️ Needs Human Review")

                for issue in issues:
                    st.write(f"- {issue}")

                st.warning(
                    "Approval is blocked until these "
                    "issues are investigated."
                )

            else:

                st.success("✅ Ready for Clerk Approval")

                st.write("✅ Required fields present")
                st.write("✅ Amount checks passed")
                st.write("✅ Date checks passed")

                st.write(
                    "✅ No matching approved invoice found"
                )

                st.warning(
                    "Passing automated checks does not "
                    "guarantee invoice accuracy or legitimacy."
                )

                confirmed = st.checkbox(
                    "I compared the extracted details with "
                    "the original invoice and confirmed "
                    "the supplier and payment details.",
                    key=f"confirm_{file_hash}"
                )

                if st.button(
                    "Record Clerk Approval",
                    disabled=not confirmed,
                    type="primary"
                ):

                    if confirmed:

                        if save_invoice(invoice):

                            st.session_state.pop(
                                "invoice", None
                            )

                            st.session_state[
                                "approval_message"
                            ] = (
                                "Approval recorded successfully. "
                                "No payment has been initiated."
                            )

                            st.rerun()

                        else:

                            st.error(
                                "Approval could not be recorded. "
                                "The invoice may already exist "
                                "or contain invalid identifiers."
                            )

            with st.expander("View extracted JSON"):

                st.json(invoice)

                st.download_button(
                    "Download extracted JSON",
                    data=json.dumps(
                        invoice,
                        indent=4,
                        ensure_ascii=False
                    ),
                    file_name="extracted_invoice.json",
                    mime="application/json"
                )

    else:

        st.session_state.pop("invoice", None)
        st.session_state.pop("file_hash", None)

        st.info(
            "Upload a PDF, PNG or JPG invoice to begin."
        )

    if "approval_message" in st.session_state:

        st.success(
            st.session_state.pop("approval_message")
        )

elif page == "Approval History":

    st.header("Approval History")

    st.write(
        "View invoices that have been approved by a clerk."
    )

    history = get_invoice_history()

    if history:

        df = pd.DataFrame(history)

        df = df.rename(columns={
            "vendor_name": "Vendor Name",
            "invoice_number": "Invoice Number",
            "total": "Total",
            "currency": "Currency",
            "approved_at": "Approved At"
        })

        st.metric(
            "Total Approved Invoices",
            len(df)
        )

        st.dataframe(
            df,
            width="stretch",
            hide_index=True
        )

        st.download_button(
            "Download Approval History",
            data=df.to_csv(index=False),
            file_name="approval_history.csv",
            mime="text/csv"
        )

    else:

        st.info("No approved invoices found.")

elif page == "About":

    st.header("About InvoiceGuard")

    st.write(
        "InvoiceGuard is a prototype designed to help "
        "city council clerks process supplier invoices "
        "more efficiently and reduce avoidable errors."
    )

    st.subheader("Key Features")

    st.markdown("""
- AI-powered invoice extraction
- PDF and scanned image support
- Required field validation
- Invoice amount verification
- Invoice date validation
- Duplicate invoice detection
- Mandatory human confirmation
- Approval history
- Automatic retries for temporary AI service failures
- User-friendly API error messages
- JSON and CSV export
    """)

    st.subheader("Known Limitations")

    st.markdown("""
- AI extraction can produce incorrect information.
- Poor-quality scans may require manual review.
- Duplicate detection depends on vendor name and invoice number.
- Supplier aliases may not be detected as duplicates.
- API availability and quota limits may affect extraction.
- Automatic retries cannot guarantee AI service availability.
- Approval history is stored in a local SQLite database.
- This prototype does not include authentication.
- The application does not initiate actual payments.
    """)

    st.subheader("Technology Stack")

    st.write(
        "Python, Streamlit, Google Gemini AI, "
        "Pandas and SQLite."
    )

    st.divider()

    st.write("Developed by Vura Abhi")

    st.caption(
        "SmartDocs Associate Developer - Early Careers Challenge"
    )