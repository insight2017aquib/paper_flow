import requests

EPMC_API = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"

def search_europe_pmc(query, max_results=10):
    """
    Search Europe PMC and return metadata + direct PDF links if available.
    """
    try:
        params = {
            "query": query,
            "resultType": "core", # Core gives us full metadata including fullTextIdList
            "format": "json",
            "pageSize": max_results
        }
        
        r = requests.get(EPMC_API, params=params, timeout=15)
        if r.status_code != 200:
            return []
            
        data = r.json()
        results = data.get("resultList", {}).get("result", [])
        
        papers = []
        for paper in results:
            title = paper.get("title", "Untitled")
            year = str(paper.get("pubYear", ""))
            
            author_string = paper.get("authorString", "")
            first_author = author_string.split(',')[0].strip() if author_string else ""
            
            doi = paper.get("doi")
            pmid = paper.get("pmid")
            
            # PDF Link Construction
            # If isOpenAccess is 'Y', Europe PMC usually hosts the PDF at:
            # https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML (for xml)
            # Or https://europepmc.org/articles/{pmcid}?pdf=render
            
            pdf_url = None
            pmcid = paper.get("pmcid")
            is_oa = paper.get("isOpenAccess") == "Y"
            
            if is_oa and pmcid:
                pdf_url = f"https://europepmc.org/articles/{pmcid}?pdf=render"
                
            papers.append({
                "title": title,
                "year": year,
                "first_author": first_author,
                "authors": author_string,
                "doi": doi,
                "pmid": pmid,
                "pdf_url": pdf_url,
                "source": "Europe PMC"
            })
            
        return papers
        
    except Exception as e:
        print(f"Europe PMC search error: {e}")
        return []

def get_europe_pmc_pdf_by_doi(doi):
    """Fallback method: Find Europe PMC PDF using a DOI."""
    try:
        params = {
            "query": f'DOI:"{doi}"',
            "resultType": "core",
            "format": "json"
        }
        r = requests.get(EPMC_API, params=params, timeout=15)
        if r.status_code == 200:
            results = r.json().get("resultList", {}).get("result", [])
            if results:
                paper = results[0]
                pmcid = paper.get("pmcid")
                is_oa = paper.get("isOpenAccess") == "Y"
                if is_oa and pmcid:
                    return f"https://europepmc.org/articles/{pmcid}?pdf=render"
        return None
    except Exception:
        return None
