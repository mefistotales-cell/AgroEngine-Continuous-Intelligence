"""Docling ile PDF tablolarını yapılandırılmış olarak çıkarır (OCR kapalı; metin katmanlı PDF).
Kullanım: python3 -I docling_tablo.py <pdf> <cikti.json>
Çıktı: [{sira, sayfa, onceki_metin (başlık adayı), hucreler: [[metin,...],...], basliklar: satır indeksleri}]"""
import sys, json, time
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions, TableFormerMode

pdf, out = sys.argv[1], sys.argv[2]
op = PdfPipelineOptions(do_ocr=False, do_table_structure=True)
op.table_structure_options.mode = TableFormerMode.ACCURATE
op.table_structure_options.do_cell_matching = True
conv = DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=op)})
t0 = time.time()
doc = conv.convert(pdf).document
kay = []
for i, tb in enumerate(doc.tables):
    sf = tb.prov[0].page_no if tb.prov else None
    g = tb.data.grid
    hucre = [[c.text for c in row] for row in g]
    bas = sorted({c.start_row_offset_idx for row in g for c in row if c.column_header})
    cap = tb.caption_text(doc) if hasattr(tb, "caption_text") else ""
    kay.append(dict(sira=i, sayfa=sf, baslik=cap, hucreler=hucre, baslik_satirlari=bas))
json.dump(kay, open(out, "w", encoding="utf-8"), ensure_ascii=False)
print(pdf, "tablo", len(kay), "süre", round(time.time() - t0), "sn")
