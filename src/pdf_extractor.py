"""
Utility module to extract tabular data from official ISSSTE PDF reports
(such as Statistical Yearbooks or Transparency / PNT responses) into clean CSV files.
"""

from pathlib import Path
import pdfplumber
import pandas as pd


def extract_tables_from_pdf(pdf_path: str, output_csv_path: str, pages: list[int] | None = None) -> pd.DataFrame:
    """
    Extracts tables from a native PDF document and saves them as a consolidated CSV.

    Args:
        pdf_path: Path to the input PDF file.
        output_csv_path: Path where the resulting CSV file will be saved.
        pages: Optional list of 1-based page numbers to extract. If None, scans all pages.

    Returns:
        A pandas DataFrame containing the extracted rows.
    """
    pdf_file = Path(pdf_path)
    if not pdf_file.exists():
        raise FileNotFoundError(f"Input PDF not found at: {pdf_file}")

    extracted_frames = []

    with pdfplumber.open(pdf_file) as pdf:
        target_pages = [pdf.pages[p - 1] for p in pages] if pages else pdf.pages

        for idx, page in enumerate(target_pages, start=1):
            tables = page.extract_tables()
            for table in tables:
                if not table or len(table) < 2:
                    continue
                # Clean line breaks inside cells
                cleaned_table = [
                    [cell.replace("\n", " ").strip() if cell else "" for cell in row]
                    for row in table
                ]
                df_page = pd.DataFrame(cleaned_table[1:], columns=cleaned_table[0])
                df_page["source_page"] = page.page_number
                extracted_frames.append(df_page)

    if not extracted_frames:
        raise ValueError("No valid tables were detected in the specified PDF pages.")

    consolidated_df = pd.concat(extracted_frames, ignore_index=True)

    output_file = Path(output_csv_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    consolidated_df.to_csv(output_file, index=False, encoding="utf-8-sig")

    return consolidated_df


if __name__ == "__main__":
    print("ISSSTE PDF Table Extractor ready. Import `extract_tables_from_pdf` to process raw reports.")
