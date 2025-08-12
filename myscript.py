# Configuration
# template_files = {
#     "eir": {"path": "eir_template.pdf", "label": "EIR No:-", "prefix": "252802", "output_type": "pdf"},
#     "drf": {"path": "drf_template.pdf", "label": "DRF Number :", "prefix": "DPD/25050", "output_type": "image"},
#     # "performa": {"path": "performa_template.pdf", "label": "Performa Invoice", "prefix": "PI", "output_type": "pdf"}
# }

import fitz  # PyMuPDF
from PIL import Image
import os

# Configuration
template_files = {
    # "eir": {"path": "eir_template.pdf", "placeholder": "5474095904", "prefix": "547409", "output_type": "pdf"},
    "drf": {"path": "drf_template.pdf", "placeholder": "DPD/250500002", "prefix": "DPD/2550", "output_type": "image"},
    # "performa": {"path": "performa_template.pdf", "placeholder": "Performa Invoice", "prefix": "PI", "output_type": "pdf"}
}

output_folder = "output"
os.makedirs(output_folder, exist_ok=True)

num_files_to_generate = 150  # Number of variations

def replace_placeholder(pdf_path, placeholder_text, new_text):
    doc = fitz.open(pdf_path)
    for page in doc:
        found = page.search_for(placeholder_text)
        for rect in found:
            # Redact (white out)
            page.add_redact_annot(rect, fill=(1, 1, 1))
        page.apply_redactions()

        for rect in found:
            # page.insert_text(rect.tl, new_text, fontsize=11, color=(0, 0, 0))
            x, y = rect.tl
            x += 2    # shift right by 2 points
            y += 8    # shift up by 1 point
            page.insert_text((x, y), new_text, fontsize=11, color=(0, 0, 0))

    return doc

def save_pdf_as_image(pdf, output_path):
    pix = pdf[0].get_pixmap(dpi=200)
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    img.save(output_path, "JPEG")

# Main loop
for i in range(1, num_files_to_generate + 1):
    for key, cfg in template_files.items():
        new_value = f"{cfg['prefix']}{1000 + i}"
        doc = replace_placeholder(cfg['path'], cfg['placeholder'], new_value)

        if cfg["output_type"] == "pdf":
            out_path = os.path.join(output_folder, f"{key}_{i}.pdf")
            doc.save(out_path)
        elif cfg["output_type"] == "image":
            out_path = os.path.join(output_folder, f"{key}_{i}.jpg")
            save_pdf_as_image(doc, out_path)

        doc.close()
