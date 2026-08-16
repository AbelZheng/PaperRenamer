import os, re, requests
from PyPDF2 import PdfReader
from pdfminer.high_level import extract_text
import fitz
import bibtexparser

def extract_pdf_metadata(pdf_path):
    meta = {}
    try:
        r = PdfReader(pdf_path)
        info = r.metadata
        meta.update({k.lower(): v for k, v in info.items() if isinstance(v, str)})
    except Exception: pass
    try:
        doc = fitz.open(pdf_path)
        meta.update({k.lower(): v for k, v in doc.metadata.items() if isinstance(v, str)})
        doc.close()
    except Exception: pass
    return meta

def extract_text_info(pdf_path):
    try:
        doc = fitz.open(pdf_path)
        text = doc[0].get_text()
        doc.close()
        return text
    except Exception:
        try:
            return extract_text(pdf_path, maxpages=1)
        except Exception:
            return ""

def extract_doi(text):
    m = re.search(r'\b10\.\d{4,9}/[-._;()/:A-Z0-9]+\b', text, re.I)
    if m:
        return m.group(0)
    text_joined = text.replace('\n', ' ').replace('\r', ' ')
    m = re.search(r'\b10\.\d{4,9}/[-._;()/:A-Z0-9]+\b', text_joined, re.I)
    if m:
        return m.group(0)
    m = re.search(r'10\.\d{4,9}/[^\s]{5,}', text_joined, re.I)
    if m:
        return m.group(0).rstrip('.')
    return ""

def extract_arxiv_id(text):
    m = re.search(r'arXiv:\s?(\d{4}\.\d{4,5})', text)
    return m.group(1) if m else ""

def extract_bibtex_metadata(bibtex_path):
    try:
        with open(bibtex_path, encoding='utf-8') as f:
            bib = bibtexparser.load(f)
        entry = bib.entries[0]
        return {k.lower(): v for k, v in entry.items()}
    except Exception:
        return {}

def query_crossref(doi):
    url = "https://api.crossref.org/works/" + doi
    try:
        r = requests.get(url, timeout=8)
        if r.status_code == 200:
            d = r.json()["message"]
            authors = "; ".join([a.get("family","") + ", " + a.get("given","") for a in d.get("author",[])])
            first_author_surname = ""
            author_list = d.get("author", [])
            if author_list:
                first_author_surname = author_list[0].get("family", "")
            date_obj = (d.get("published-print") or d.get("published-online") or
                        d.get("issued") or d.get("created") or {})
            year = str(date_obj.get("date-parts", [[None]])[0][0]) if date_obj else ""
            journal = (d.get("short-container-title", [""])[0] or
                       d.get("container-title", [""])[0])
            return {
                "title": d.get("title", [""])[0],
                "author": authors,
                "name": first_author_surname,
                "yyyy": year,
                "year": year,
                "journal": journal,
                "volume": d.get("volume", ""),
                "issue": d.get("issue", ""),
                "pages": d.get("page", ""),
                "doi": doi,
                "issn": d.get("ISSN", [""])[0] if d.get("ISSN") else "",
                "publisher": d.get("publisher", "")
            }
    except Exception as e:
        print("CrossRef error:", e)
        return {}
    return {}

def query_arxiv(arxiv_id):
    url = "http://export.arxiv.org/api/query?id_list=" + arxiv_id
    try:
        r = requests.get(url, timeout=8)
        if r.status_code == 200:
            import xml.etree.ElementTree as ET
            root = ET.fromstring(r.content)
            entry = root.find('{http://www.w3.org/2005/Atom}entry')
            title = entry.find('{http://www.w3.org/2005/Atom}title').text.strip()
            author_elems = entry.findall('{http://www.w3.org/2005/Atom}author')
            author_names = [a.find('{http://www.w3.org/2005/Atom}name').text for a in author_elems]
            authors = "; ".join(author_names)
            first_author_surname = ""
            if author_names:
                parts = author_names[0].split()
                first_author_surname = parts[-1] if parts else author_names[0]
            year = entry.find('{http://www.w3.org/2005/Atom}published').text[:4]
            return {
                "title": title, "author": authors, "name": first_author_surname,
                "journal": "arXiv", "year": year, "yyyy": year, "arxiv_id": arxiv_id
            }
    except Exception:
        return {}
    return {}

def extract_candidates(text):
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    title, author, journal, year, volume, issue, pages, issn = "", "", "", "", "", "", "", ""
    title_candidates = []
    noise_patterns = [
        r'(?i)^https?://',
        r'(?i)^doi\s*[:.]?\s*10\.',
        r'(?i)^(Abstract|Introduction|References?|Keywords?|Acknowledgments?|Conclusion|Discussion|Methods?|Results?)',
        r'(?i)^(ARTICLE\s+IN\s+PRESS|Received|Accepted|Published|Cite\s+this)',
    ]
    for i, l in enumerate(lines[:10]):
        if 10 < len(l) < 200:
            if not any(re.search(p, l) for p in noise_patterns):
                title_candidates.append(l)
    if title_candidates:
        mid_candidates = [l for l in title_candidates if 30 < len(l) < 120]
        if mid_candidates:
            title = max(mid_candidates, key=lambda l: len(l))
        else:
            title = max(title_candidates, key=lambda l: len(l))

    author_candidates = [l for l in lines if (',' in l or 'and' in l or 'et al' in l) and len(l) < 70]
    if author_candidates:
        author = author_candidates[0]

    for l in lines:
        m = re.search(r'\b(19|20)\d{2}\b', l)
        if m and not year:
            year = m.group(0)
        if 'Vol' in l or 'Volume' in l: volume = l
        if 'Issue' in l or 'No.' in l: issue = l
        if re.search(r'pp\.|pages', l): pages = l
        if 'ISSN' in l: issn = l
        if re.match(r'^[A-Z][A-Za-z0-9 \-]{8,}$', l) and not journal: journal = l
    return dict(title=title, author=author, journal=journal, year=year, volume=volume, issue=issue, pages=pages, issn=issn)

def get_complete_metadata(pdf_path, bibtex_path=None):
    meta = extract_pdf_metadata(pdf_path)
    text = extract_text_info(pdf_path)
    doi = extract_doi(text)
    arxiv_id = extract_arxiv_id(text)
    bibtex_meta = extract_bibtex_metadata(bibtex_path) if bibtex_path else {}
    candidates = extract_candidates(text)
    crossref_info = query_crossref(doi) if doi else {}
    arxiv_info = query_arxiv(arxiv_id) if arxiv_id else {}

    result = {}
    if crossref_info:
        result.update({k: v for k, v in crossref_info.items() if v})
    if arxiv_info and not result.get('title'):
        result.update({k: v for k, v in arxiv_info.items() if v and k not in result})
    result.update({k: v for k, v in bibtex_meta.items() if v and k not in result})
    result.update({k: v for k, v in meta.items() if v and k not in result})
    result.update({k: v for k, v in candidates.items() if v and k not in result})
    if not result.get('yyyy'):
        result['yyyy'] = result.get('year', '')
    for k in ['title', 'author', 'name', 'journal', 'year', 'yyyy', 'volume', 'issue', 'pages', 'doi', 'issn', 'publisher', 'arxiv_id']:
        if k not in result:
            result[k] = ""
    return result

def sanitize_filename(s):
    return re.sub(r'[\\/:*?"<>|]', '_', s).strip()

def make_filename(meta, template="{name}-{yyyy}-{journal}-{title}"):
    return sanitize_filename(template.format(**{k: meta.get(k, "") for k in meta}))[:160]

# --- TEST ALL 3 FILES ---
test_dir = '/sessions/magical-kind-heisenberg/mnt/PapperRenamer-main/test'
for f in sorted(os.listdir(test_dir)):
    if f.endswith('.pdf'):
        path = os.path.join(test_dir, f)
        meta = get_complete_metadata(path)
        print('=' * 80)
        print('FILE:', f)
        print('DOI:', meta.get("doi", ""))
        print('TITLE:', meta.get("title", ""))
        print('AUTHOR:', meta.get("author", ""))
        print('NAME:', meta.get("name", ""))
        print('JOURNAL:', meta.get("journal", ""))
        print('YEAR:', meta.get("year", ""))
        print('YYYY:', meta.get("yyyy", ""))
        print('PUBLISHER:', meta.get("publisher", ""))
        template = '{name}-{yyyy}-{journal}-{title}'
        print('NEW NAME:', make_filename(meta, template) + '.pdf')
        print()
