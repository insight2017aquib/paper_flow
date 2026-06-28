import requests
import xml.etree.ElementTree as ET
import time

ARXIV_API = "http://export.arxiv.org/api/query"

def search_arxiv(query, max_results=10):
    """
    Search arXiv for a keyword and return a list of paper metadata and PDF links.
    """
    try:
        params = {
            "search_query": f"all:{query}",
            "start": 0,
            "max_results": max_results
        }
        
        # arXiv asks for 3 seconds between requests if doing bulk, 
        # but for a single search, normal request is fine.
        r = requests.get(ARXIV_API, params=params, timeout=15)
        if r.status_code != 200:
            return []
            
        root = ET.fromstring(r.content)
        
        # Define namespace for atom XML
        ns = {'atom': 'http://www.w3.org/2005/Atom'}
        
        papers = []
        for entry in root.findall('atom:entry', ns):
            title = entry.find('atom:title', ns).text.replace('\n', ' ').strip()
            
            published = entry.find('atom:published', ns).text
            year = published.split('-')[0] if published else ""
            
            authors = []
            for author in entry.findall('atom:author', ns):
                name = author.find('atom:name', ns).text
                if name:
                    authors.append(name)
                    
            first_author = authors[0] if authors else ""
            
            # Find PDF link
            pdf_url = None
            doi = None
            
            for link in entry.findall('atom:link', ns):
                if link.attrib.get('title') == 'pdf':
                    pdf_url = link.attrib.get('href')
                
                # Sometime arXiv includes DOI in a link or a specific arxiv:doi tag
                if 'doi.org' in link.attrib.get('href', ''):
                    doi = link.attrib.get('href').replace('http://dx.doi.org/', '').replace('https://doi.org/', '')
            
            if pdf_url and not pdf_url.endswith('.pdf'):
                pdf_url += '.pdf'
                
            papers.append({
                "title": title,
                "year": year,
                "first_author": first_author,
                "authors": ", ".join(authors),
                "doi": doi,
                "pdf_url": pdf_url,
                "source": "arXiv"
            })
            
        return papers
        
    except Exception as e:
        print(f"arXiv search error: {e}")
        return []
