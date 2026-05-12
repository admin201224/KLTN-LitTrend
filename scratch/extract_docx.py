import os
import shutil
import zipfile
import xml.etree.ElementTree as ET

def extract_text_from_docx(docx_path, output_txt_path):
    try:
        with zipfile.ZipFile(docx_path, 'r') as zip_ref:
            xml_content = zip_ref.read('word/document.xml')
            tree = ET.fromstring(xml_content)
            
            # Namespace for docx
            ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
            
            texts = []
            for paragraph in tree.findall('.//w:p', ns):
                paragraph_text = []
                for run in paragraph.findall('.//w:t', ns):
                    if run.text:
                        paragraph_text.append(run.text)
                texts.append("".join(paragraph_text))
            
            with open(output_txt_path, 'w', encoding='utf-8') as f:
                f.write("\n".join(texts))
            return True
    except Exception as e:
        print(f"Error: {e}")
        return False

# Find the file first
files = os.listdir('.')
target = None
for f in files:
    if f.endswith('.docx') and 'multi-agent' in f:
        target = f
        break

if target:
    if extract_text_from_docx(target, 'thesis_report_content.txt'):
        print("Successfully extracted text to thesis_report_content.txt")
    else:
        print("Failed to extract text")
else:
    print("Source docx not found")
