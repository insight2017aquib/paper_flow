import requests
import time

S2_API = "https://api.semanticscholar.org/graph/v1/paper/search"
S2_PAPER_API = "https://api.semanticscholar.org/graph/v1/paper/"

def search_semantic_scholar(query, max_results=10):
    """
    Search Semantic Scholar for a keyword and return metadata + OpenAccess PDF links.
    """
    try:
        # We can ask for multiple fields directly in the search
        params = {
            "query": query,
            "limit": max_results,
            "fields": "title,year,authors,externalIds,openAccessPdf"
        }
        
        # 1 request per second is polite for free tier without API key
        time.sleep(1.0)
        
        r = requests.get(S2_API, params=params, timeout=15)
        if r.status_code != 200:
            return []
            
        data = r.json()
        results = data.get("data", [])
        
        papers = []
        for paper in results:
            title = paper.get("title", "Untitled")
            year = str(paper.get("year", ""))
            
            authors_list = paper.get("authors", [])
            authors = [a.get("name") for a in authors_list if a.get("name")]
            first_author = authors[0] if authors else ""
            
            # DOI
            externalIds = paper.get("externalIds", {})
            doi = externalIds.get("DOI")
            pmid = externalIds.get("PubMed")
            
            # PDF Link
            pdf_url = None
            oa_pdf = paper.get("openAccessPdf")
            if oa_pdf and isinstance(oa_pdf, dict):
                pdf_url = oa_pdf.get("url")
                
            papers.append({
                "title": title,
                "year": year,
                "first_author": first_author,
                "authors": ", ".join(authors),
                "doi": doi,
                "pmid": pmid,
                "pdf_url": pdf_url,
                "source": "Semantic Scholar"
            })
            
        return papers
        
    except Exception as e:
        print(f"Semantic Scholar search error: {e}")
        return []

def get_semantic_scholar_pdf_by_doi(doi):
    """Fallback method: Try to find a PDF link for a specific DOI."""
    try:
        time.sleep(1.0)
        # S2 supports querying by DOI directly
        url = f"{S2_PAPER_API}DOI:{doi}"
        params = {"fields": "openAccessPdf"}
        
        r = requests.get(url, params=params, timeout=15)
        if r.status_code == 200:
            data = r.json()
            oa_pdf = data.get("openAccessPdf")
            if oa_pdf and isinstance(oa_pdf, dict):
                return oa_pdf.get("url")
        return None
    except Exception:
        return None
