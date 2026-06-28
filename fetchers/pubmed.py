import requests
import time

PUBMED_SEARCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
PUBMED_SUMMARY = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"

def search_pubmed(query, max_results=10):
    """
    Search PubMed for a query and return a list of paper metadata.
    Does not download PDFs, just finds the metadata (Title, Year, Authors, DOI).
    """
    try:
        params = {
            "db": "pubmed",
            "term": query,
            "retmode": "json",
            "retmax": max_results
        }
        r = requests.get(PUBMED_SEARCH, params=params, timeout=15)
        if r.status_code != 200:
            return []
            
        data = r.json()
        id_list = data.get("esearchresult", {}).get("idlist", [])
        
        if not id_list:
            return []
            
        # Add rate limit delay (PubMed asks for max 3/sec without API key)
        time.sleep(0.35)
        
        summary_params = {
            "db": "pubmed",
            "id": ",".join(id_list),
            "retmode": "json"
        }
        
        r_sum = requests.get(PUBMED_SUMMARY, params=summary_params, timeout=15)
        if r_sum.status_code != 200:
            return []
            
        sum_data = r_sum.json()
        results = sum_data.get("result", {})
        
        papers = []
        for pmid in id_list:
            paper_info = results.get(pmid)
            if not paper_info:
                continue
                
            title = paper_info.get("title", "Untitled")
            
            # Extract DOI
            doi = None
            for article_id in paper_info.get("articleids", []):
                if article_id.get("idtype") == "doi":
                    doi = article_id.get("value")
                    break
            
            # Extract Year from pubdate
            pubdate = paper_info.get("pubdate", "")
            year = pubdate.split(" ")[0] if pubdate else ""
            
            # Authors
            authors = []
            for author in paper_info.get("authors", []):
                authors.append(author.get("name", ""))
            first_author = authors[0] if authors else ""
            
            papers.append({
                "title": title,
                "doi": doi,
                "year": year,
                "first_author": first_author,
                "authors": ", ".join(authors),
                "pmid": pmid,
                "source": "PubMed"
            })
            
        return papers
        
    except Exception as e:
        print(f"PubMed search error: {e}")
        return []
