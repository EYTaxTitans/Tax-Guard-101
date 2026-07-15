from pathlib import Path
import sys
import uuid
from typing import List

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse

from tax_guard.client_report import generate_client_report
from tax_guard.ingestion import parse_records

app = FastAPI(title="Tax Guard Demo", version="1.0.0")
REPORT_PATH = Path("reports/client_report.pdf")


@app.get("/", response_class=HTMLResponse)
def index() -> HTMLResponse:
    return HTMLResponse(
        content="""
        <!doctype html>
        <html lang="en">
        <head>
          <meta charset="utf-8" />
          <meta name="viewport" content="width=device-width, initial-scale=1" />
          <title>Tax Guard Demo</title>
          <style>
            body { font-family: Arial, sans-serif; margin: 0; background: #f6f6f6; color: #1f1f1f; }
            .container { max-width: 1200px; margin: 0 auto; padding: 40px 24px; }
            .card { background: white; border-radius: 16px; padding: 24px; box-shadow: 0 10px 30px rgba(0,0,0,0.08); }
            .hero { display: flex; justify-content: space-between; align-items: center; gap: 20px; margin-bottom: 20px; }
            .hero h1 { margin: 4px 0; font-size: 28px; }
            .hero p { color: #666; margin: 0; }
            .pill { display: inline-block; background: #f4b400; padding: 6px 12px; border-radius: 999px; font-weight: bold; }
            .panel { background: #fafafa; border: 1px solid #ececec; border-radius: 12px; padding: 16px; }
            .dropzone { border: 2px dashed #f4b400; border-radius: 12px; padding: 24px; text-align: center; background: #fffdf6; cursor: pointer; }
            .dropzone.dragover { background: #fff2bf; }
            .template-row { display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0 16px; }
            .template-btn { background: #f4b400; color: #1f1f1f; border: none; padding: 8px 12px; border-radius: 999px; cursor: pointer; font-weight: bold; }
            button { background: #1f1f1f; color: white; border: none; padding: 12px 18px; border-radius: 10px; cursor: pointer; font-size: 16px; }
            button:hover { background: #333; }
            input, select { width: 100%; padding: 10px; margin-top: 8px; margin-bottom: 12px; border-radius: 8px; border: 1px solid #d9d9d9; }
            .result { margin-top: 16px; padding: 12px; background: #f9f9f9; border-radius: 10px; }
            .guidance { background: #fff9e6; padding: 12px; border-radius: 10px; }
            .stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-top: 12px; }
            .stat-card { background: white; border-radius: 10px; padding: 12px; border: 1px solid #ececec; }
            .stat-card strong { display: block; font-size: 20px; }
            .hidden { display: none; }
          </style>
        </head>
        <body>
          <div class="container">
            <div class="card">
              <div class="hero">
                <div>
                  <span class="pill">AI Tax & Customs Platform</span>
                  <h1>Tax GUARD <span style="font-size: 18px; font-weight: 500; color: #555;">GCC Unified AI Platform for Reconciliation of Tax and Duties</span></h1>
                  <p>Upload customs declarations, VAT returns, corporate tax schedules, accounting records, and supporting documents to generate a client-specific report with reconciliations, risks, regulatory approvals, and FTA/CEPA opportunities.</p>
                </div>
              </div>
              <div class="panel">
                <form id="demoForm" enctype="multipart/form-data">
                  <label>Client name</label>
                  <input name="client_name" value="Alpha Industries" />
                  <label>Country</label>
                  <select name="country" id="countrySelect">
                    <option value="UAE">UAE</option>
                    <option value="Saudi Arabia">Saudi Arabia</option>
                    <option value="Bahrain">Bahrain</option>
                    <option value="Oman">Oman</option>
                    <option value="Qatar">Qatar</option>
                  </select>
                  <div class="template-row">
                    <button type="button" class="template-btn" onclick="applyTemplate('customs')">Customs + VAT</button>
                    <button type="button" class="template-btn" onclick="applyTemplate('excise')">Excise + Inventory</button>
                    <button type="button" class="template-btn" onclick="applyTemplate('full')">Full Reconciliation</button>
                  </div>
                  <div id="dropzone" class="dropzone">
                    <strong>Drag and drop files here</strong>
                    <div>or click to select Excel, Word, PDF, or CSV files</div>
                    <input id="fileInput" name="files" type="file" multiple class="hidden" />
                  </div>
                  <div id="selectedFiles" style="margin-top: 10px; color: #666;"></div>
                  <button type="button" onclick="submitForm()" style="margin-top: 14px;">Generate report</button>
                </form>
                <div id="result" class="result">No report generated yet.</div>
                <div id="guidance" class="guidance" style="margin-top: 12px;"></div>
              </div>
            </div>
          </div>
          <script>
            const dropzone = document.getElementById('dropzone');
            const fileInput = document.getElementById('fileInput');
            const selectedFiles = document.getElementById('selectedFiles');

            dropzone.addEventListener('click', () => fileInput.click());
            dropzone.addEventListener('dragover', (e) => { e.preventDefault(); dropzone.classList.add('dragover'); });
            dropzone.addEventListener('dragleave', () => dropzone.classList.remove('dragover'));
            dropzone.addEventListener('drop', (e) => {
              e.preventDefault();
              dropzone.classList.remove('dragover');
              fileInput.files = e.dataTransfer.files;
              updateSelectedFiles();
            });
            fileInput.addEventListener('change', updateSelectedFiles);

            function updateSelectedFiles() {
              const names = Array.from(fileInput.files || []).map(f => f.name).join(', ');
              selectedFiles.textContent = names ? `Selected files: ${names}` : 'No files selected yet.';
            }

            function applyTemplate(type) {
              const templates = {
                customs: ['customs_declaration.pdf', 'vat_return.xlsx'],
                excise: ['excise_return.docx', 'inventory.csv'],
                full: ['customs_declaration.pdf', 'vat_return.xlsx', 'accounting.xlsx', 'inventory.csv']
              };
              const dt = new DataTransfer();
              templates[type].forEach(name => {
                const file = new File(['sample'], name, { type: 'application/octet-stream' });
                dt.items.add(file);
              });
              fileInput.files = dt.files;
              updateSelectedFiles();
            }

            async function submitForm() {
              const form = document.getElementById('demoForm');
              const formData = new FormData(form);
              const result = document.getElementById('result');
              result.innerHTML = 'Generating report...';
              const response = await fetch('/generate', { method: 'POST', body: formData });
              const data = await response.json();
              result.innerHTML = `<strong>${data.message}</strong><br /><a href="${data.pdf_url}" target="_blank">Open PDF</a>`;
            }

            async function loadGuidance() {
              const country = document.getElementById('countrySelect').value;
              const response = await fetch(`/guidance?country=${encodeURIComponent(country)}`);
              const data = await response.json();
              document.getElementById('guidance').innerHTML = `<strong>Regulatory / FTA guidance for ${country}</strong><br />${data.guidance.join('<br />')}`;
            }
            document.getElementById('countrySelect').addEventListener('change', loadGuidance);
            loadGuidance();
          </script>
        </body>
        </html>
        """,
        status_code=200,
    )


@app.post("/generate")
async def generate_demo_report(client_name: str = Form("Client"), country: str = Form("UAE"), files: List[UploadFile] = File(default=[])) -> JSONResponse:
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    upload_dir = Path("reports/uploads") / str(uuid.uuid4())
    upload_dir.mkdir(parents=True, exist_ok=True)

    all_records = []
    for upload in files:
        if not upload.filename:
            continue
        file_path = upload_dir / upload.filename
        with file_path.open("wb") as handle:
            handle.write(await upload.read())
        parsed = parse_records(str(file_path))
        all_records.append(parsed)

    merged_records = {"extracted": [], "source": "uploaded-files"}
    for item in all_records:
        merged_records["extracted"].extend(item.get("extracted", []))

    generate_client_report(merged_records, client_name, str(REPORT_PATH), country=country)
    return JSONResponse({"message": f"Client-specific report generated for {client_name}", "pdf_url": "/download"})


@app.get("/guidance")
def get_guidance(country: str = "UAE") -> JSONResponse:
    guidance = {
        "UAE": [
            "Check UAE customs import permits and licensing requirements before the first shipment.",
            "Verify certificate of origin and preferential duty eligibility for UAE-CEPA and GCC trade arrangements.",
            "Confirm that customs declarations, VAT returns and excise filings are aligned with the filing calendar.",
        ],
        "Saudi Arabia": [
            "Review ZATCA e-invoicing and customs filing requirements before import and export.",
            "Verify import permits or sector-specific approvals for regulated goods.",
            "Assess origin documentation and FTA preferences available under GCC and international agreements.",
        ],
        "Bahrain": [
            "Confirm Bahrain customs declaration and import licensing requirements.",
            "Verify origin documentation and preferential duty eligibility under GCC arrangements.",
            "Review VAT and excise compliance for imported goods and warehouse stock movements.",
        ],
        "Oman": [
            "Review Oman customs declaration and import licensing requirements.",
            "Check origin documentation and available preferential treatment under GCC and bilateral arrangements.",
            "Verify VAT and excise obligations for imported goods and warehouse movements.",
        ],
        "Qatar": [
            "Confirm Qatar customs declaration and import permit requirements for regulated goods.",
            "Verify certificate of origin and preferential duty eligibility under available trade agreements.",
            "Assess customs valuation and VAT compliance before release of goods.",
        ],
    }
    return JSONResponse({"guidance": guidance.get(country, guidance["UAE"])})


@app.get("/download")
def download_report() -> FileResponse:
    if not REPORT_PATH.exists():
        raise HTTPException(status_code=404, detail="Report not found")
    return FileResponse(REPORT_PATH, media_type="application/pdf", filename="client_report.pdf")
