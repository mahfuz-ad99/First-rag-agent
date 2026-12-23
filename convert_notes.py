import zipfile, re, html

SRC = "data/ECEg2201_Chapter1_Pure_Note.docx"
z = zipfile.ZipFile(SRC)
xml = z.read("word/document.xml").decode("utf-8")

xml = re.sub(r"</w:p>", "\n", xml)
xml = re.sub(r"<w:br[^>]*/>", "\n", xml)
xml = re.sub(r"</w:tc>", " | ", xml)
xml = re.sub(r"</w:tr>", "\n", xml)
text = html.unescape(re.sub(r"<[^>]+>", "", xml))

open("data/notes.txt", "w", encoding="utf-8").write(text)
print(len(text), "characters written")
print("0.67 found:", "0.67" in text)