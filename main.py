import json
import google.generativeai as genai


# ----------------------------------------------------------
# 1. CONFIGURE GEMINI
# ----------------------------------------------------------

genai.configure(api_key="AIzaSyAClfpN41HnpTlfngGzoeNXxQlizw0ot_A")   # <-- put your API key


# ----------------------------------------------------------
# 2. GEMINI PDF TEXT EXTRACTION
# ----------------------------------------------------------

def extract_text_from_pdf_with_gemini(pdf_path):

    print("📤 Uploading PDF to Gemini...")

    # Upload PDF as file input (correct method)
    uploaded_file = genai.upload_file(pdf_path)

    print("📄 Extracting text .....")

    model = genai.GenerativeModel("gemini-2.5-flash-lite")

    # Ask Gemini to extract ONLY visible text
    response = model.generate_content(
        [
            uploaded_file,
            "Extract **all visible text** from each page of this PDF clearly. "
            "Return ONLY the text. No explanation, no metadata."
        ]
    )

    return response.text


# ----------------------------------------------------------
# 3. FIELD MAP FOR THE STUDY LEAVE FORM
# ----------------------------------------------------------

field_map = {
    "1. Name of the Applicant": "applicant_name",
    "2. Details of Employment": "employment_details",
    "3. Educational Qualifications": "educational_qualifications",
    "4. Married/Unmarried": "marital_status",
    "No. of dependants": "num_dependants",
    "5. Period for which the Study Leave is required": "study_leave_period",
    "6. Purpose for which Study Leave is required": "study_leave_purpose",
    "7. University /Institution to be joined": "university_details",
    "8. Copies of documents showing admission": "admission_documents_info",
    "9. (a) The nature and amount of scholarship": "scholarship_details",
    "9. (b) If any scholarship": "govt_approval_for_foreign_aid",
    "10. Whether Study Leave was granted previously": "previous_study_leave_details",
    "11. Whether any extra-Ordinary Leave was granted previously": "previous_eol_details",
    "12. State how the proposed": "relevance_to_duties",
    "13. Any other information": "other_information"
}


# ----------------------------------------------------------
# 4. MAIN PARSING FUNCTION
# ----------------------------------------------------------

def parse_study_leave_form(extracted_text):

    # Split into clean non-empty lines
    lines = [line.strip() for line in extracted_text.splitlines() if line.strip()]

    field_values = {}

    # Sort labels so longer ones match first
    sorted_labels = sorted(field_map.keys(), key=len, reverse=True)

    for i, line in enumerate(lines):

        for label in sorted_labels:

            if label in line:
                key = field_map[label]

                value_lines = []
                j = i + 1

                # Capture text until next label appears
                while j < len(lines) and not any(lb in lines[j] for lb in sorted_labels):
                    value_lines.append(lines[j])
                    j += 1

                value = " ".join(value_lines).strip()
                field_values[key] = value

    return field_values


# ----------------------------------------------------------
# 5. SAVE JSON
# ----------------------------------------------------------

def save_to_json(data, filename="study_leave_output.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    print("💾 Saved JSON to:", filename)


# ----------------------------------------------------------
# 6. MAIN PIPELINE
# ----------------------------------------------------------

def process_form(pdf_path):

    # STEP 1: Extract text using Gemini
    extracted_text = extract_text_from_pdf_with_gemini(pdf_path)

    if not extracted_text.strip():
        print("❌ ERROR: Gemini returned no text. Check your API key or input PDF.")
        return

    # STEP 2: Parse extracted text
    print("🔍 Parsing form...")
    parsed_output = parse_study_leave_form(extracted_text)

    # STEP 3: Show result
    print("\n📦 Parsed Output:")
    print(json.dumps(parsed_output, indent=4, ensure_ascii=False))

    # STEP 4: Save JSON
    save_to_json(parsed_output)


# ----------------------------------------------------------
# 7. RUN
# ----------------------------------------------------------

if __name__ == "__main__":
    pdf_path = "LeaveForm_Study.pdf"
    process_form(pdf_path)
