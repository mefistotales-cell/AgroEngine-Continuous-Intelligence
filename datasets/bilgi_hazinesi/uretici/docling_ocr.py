"""Docling ile taranmış (metin katmansız) PDF: tam sayfa OCR (Tesseract CLI, tur) + TableFormer ACCURATE.
Kullanım: python3 -I docling_ocr.py <pdf> <cikti.json>
Çıktı: {"tablolar": [{sira, sayfa, baslik, hucreler, baslik_satirlari}], "sayfa_metni": {sayfa: metin}}.
OCR çıktısı makine okumasıdır; hazineye girecek her değer sayfa görüntüsüyle ayrıca doğrulanır."""
import sys, json, time
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions, TableFormerMode, TesseractCliOcrOptions

pdf, out = sys.argv[1], sys.argv[2]
op = PdfPipelineOptions(do_ocr=True, do_table_structure=True)
op.ocr_options = TesseractCliOcrOptions(lang=["tur"], force_full_page_ocr=True)
op.table_structure_options.mode = TableFormerMode.ACCURATE
op.table_structure_options.do_cell_matching = False
conv = DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=op)})
t0 = time.time()
doc = conv.convert(pdf).document
tab = []
for i, tb in enumerate(doc.tables):
    g = tb.data.grid
    tab.append(dict(sira=i, sayfa=tb.prov[0].page_no if tb.prov else None, baslik=tb.caption_text(doc),
                    hucreler=[[c.text for c in r] for r in g],
                    baslik_satirlari=sorted({c.start_row_offset_idx for r in g for c in r if c.column_header})))
metin = {}
for it, _ in doc.iterate_items():
    if getattr(it, "prov", None) and hasattr(it, "text"):
        metin.setdefault(it.prov[0].page_no, []).append(it.text)
json.dump({"tablolar": tab, "sayfa_metni": {k: "\n".join(v) for k, v in metin.items()}}, open(out, "w", encoding="utf-8"), ensure_ascii=False)
print(pdf, "tablo", len(tab), "süre", round(time.time() - t0), "sn")
