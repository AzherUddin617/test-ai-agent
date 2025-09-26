import requests
from bs4 import BeautifulSoup

class WebScraper:
    @staticmethod
    def scrape_webpage(url: str, extract_type: str = "text") -> str:
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=15)

            if response.status_code != 200:
                return f"Error: Could not fetch webpage (status {response.status_code})"

            soup = BeautifulSoup(response.content, 'html.parser')

            for script in soup(["script", "style"]):
                script.decompose()

            if extract_type == "text":
                text = soup.get_text()
                lines = (line.strip() for line in text.splitlines())
                chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                text = '\n'.join(chunk for chunk in chunks if chunk)
                return f"Webpage content from {url}:\n{text[:2000]}..."
            elif extract_type == "links":
                links = [a.get('href') for a in soup.find_all('a', href=True)]
                return f"Links found on {url}:\n" + "\n".join(links[:50])
            elif extract_type == "title":
                title = soup.title.string if soup.title else "No title found"
                return f"Page title: {title}"
            else:
                return f"Error: Unknown extract_type '{extract_type}'"

        except Exception as e:
            return f"Error scraping webpage: {str(e)}"