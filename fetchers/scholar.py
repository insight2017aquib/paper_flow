import time
import random
from DrissionPage import ChromiumPage, ChromiumOptions

def setup_browser(browser_path=None):
    """Initialize DrissionPage Chromium browser."""
    co = ChromiumOptions()
    if browser_path:
        co.set_browser_path(browser_path)
    # Hide automation flags
    co.set_argument('--disable-blink-features=AutomationControlled')
    co.set_argument('--disable-infobars')
    co.set_user_agent('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    return ChromiumPage(co)

def check_captcha(page, message_queue=None):
    """Check if Google Scholar is asking for a CAPTCHA and wait for human."""
    if "sorry" in page.url.lower() or "ipv4.google.com/sorry" in page.url or page.ele("t:form@action=CaptchaRedirect", timeout=1):
        if message_queue:
            message_queue.put({"type": "log", "msg": "⚠️ CAPTCHA detected on Google Scholar! Please solve it in the browser window."})
            message_queue.put({"type": "captcha_wait"})
        
        # We block this thread until the user solves it and the page navigates away from the sorry page.
        while "sorry" in page.url.lower():
            time.sleep(2)
            
        if message_queue:
            message_queue.put({"type": "log", "msg": "✅ CAPTCHA solved. Resuming..."})
            message_queue.put({"type": "captcha_solved"})
        return True
    return False

def search_scholar(query, page, message_queue=None, max_results=10):
    """
    Search Google Scholar using CDP and extract citations and PDF links.
    Returns a list of metadata dictionaries.
    """
    try:
        page.get(f"https://scholar.google.com/scholar?q={query}")
        
        check_captcha(page, message_queue)
        
        # Add human-like scroll delay
        time.sleep(random.uniform(1.5, 3.0))
        page.scroll.down(random.randint(100, 300))
        
        results = []
        # Find all search result containers
        elements = page.eles('.gs_ri')
        pdf_elements = page.eles('.gs_or_ggsm')
        
        # Google Scholar usually returns 10 results per page
        for i in range(min(len(elements), max_results)):
            el = elements[i]
            
            # Title
            title_ele = el.ele('t:h3', timeout=0.1)
            title = title_ele.text if title_ele else "Untitled"
            
            # Author & Year
            meta_ele = el.ele('.gs_a', timeout=0.1)
            meta = meta_ele.text if meta_ele else ""
            
            year = ""
            import re
            year_match = re.search(r'\b(19|20)\d{2}\b', meta)
            if year_match:
                year = year_match.group(0)
                
            authors_str = meta.split('-')[0].strip()
            first_author = authors_str.split(',')[0].strip() if authors_str else ""
            
            # Check for direct PDF link alongside the result (if available)
            # Google Scholar places the [PDF] link in a separate div next to gs_ri, 
            # so we have to go up to the common parent (.gs_r)
            parent = el.parent('.gs_r')
            pdf_url = None
            if parent:
                pdf_tag = parent.ele('t:a', timeout=0.1)
                # We need to find the link in gs_or_ggsm inside this parent
                pdf_container = parent.ele('.gs_or_ggsm', timeout=0.1)
                if pdf_container:
                    a_tag = pdf_container.ele('t:a', timeout=0.1)
                    if a_tag:
                        href = a_tag.attr('href')
                        if href and href.lower().endswith('.pdf'):
                            pdf_url = href
            
            results.append({
                "title": title,
                "year": year,
                "first_author": first_author,
                "authors": authors_str,
                "doi": None, # Scholar rarely gives raw DOIs directly in search results
                "pdf_url": pdf_url,
                "source": "Google Scholar"
            })
            
        return results
        
    except Exception as e:
        if message_queue:
            message_queue.put({"type": "log", "msg": f"Scholar search error: {e}"})
        return []
