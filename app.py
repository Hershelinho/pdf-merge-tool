import streamlit as st
from pypdf import PdfReader, PdfWriter
import tempfile
import subprocess
import os
from pathlib import Path

st.title("Dokumenten-Merge-Tool")

st.write("PDF- und Word-Dateien hochladen und zu einem Master-PDF zusammenführen.")

uploaded_files = st.file_uploader(
    "Dateien auswählen",
    type=["pdf", "docx"],
    accept_multiple_files=True
)

def convert_docx_to_pdf(docx_path, output_dir):
    subprocess.run([
        "libreoffice",
        "--headless",
        "--convert-to",
        "pdf",
        "--outdir",
        output_dir,
        docx_path
    ])

if uploaded_files:

    st.write("Hochgeladene Dateien:")

    for file in uploaded_files:
        st.write(f"- {file.name}")

    if st.button("Dokumente zusammenführen"):

        merger = PdfWriter()

        with tempfile.TemporaryDirectory() as temp_dir:

            pdf_paths = []

            for uploaded_file in uploaded_files:

                file_path = os.path.join(temp_dir, uploaded_file.name)

                with open(file_path, "wb") as f:
                    f.write(uploaded_file.read())

                suffix = Path(file_path).suffix.lower()

                # PDF direkt übernehmen
                if suffix == ".pdf":
                    pdf_paths.append(file_path)

                # DOCX → PDF konvertieren
                elif suffix == ".docx":

                    convert_docx_to_pdf(file_path, temp_dir)

                    pdf_file = str(Path(file_path).with_suffix(".pdf"))

                    pdf_paths.append(pdf_file)

            # PDFs mergen
            for pdf_path in pdf_paths:

                reader = PdfReader(pdf_path)

                for page in reader.pages:
                    merger.add_page(page)

            output_path = os.path.join(temp_dir, "master_document.pdf")

            with open(output_path, "wb") as output_file:
                merger.write(output_file)

            with open(output_path, "rb") as file:

                st.download_button(
                    label="Master-PDF herunterladen",
                    data=file,
                    file_name="master_document.pdf",
                    mime="application/pdf"
                )

        st.success("Dokumente erfolgreich zusammengeführt.")
        