import requests
from bs4 import BeautifulSoup
import json
import argparse
import time

def get_item_links_from_page(page_url, headers):
    response = requests.get(page_url, headers=headers)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, 'html.parser')
    
    links = []
    table = None
    for tbl in soup.find_all('table'):
        if tbl.find('tr', class_='header'):
            table = tbl
            break
            
    if not table:
        return links
        
    for a in table.find_all('a'):
        href = a.get('href')
        if href and href.startswith('item.php'):
            links.append("https://www.deviceinfohw.ru/devices/" + href)
            
    return list(dict.fromkeys(links))

def scrape_item_page(item_url, headers):
    response = requests.get(item_url, headers=headers)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, 'html.parser')
    
    table = soup.find('table')
    if not table:
        return None
        
    device_data = {'URL': item_url}
    
    for tr in table.find_all('tr'):
        if tr.get('class') and 'header' in tr.get('class'):
            continue
        
        tds = tr.find_all('td')
        if len(tds) >= 2:
            key = tds[0].get_text(strip=True)
            value = tds[1].get_text(separator=' ', strip=True).replace('\xa0', '').strip()
            device_data[key] = value
            
    return device_data

def main():
    parser = argparse.ArgumentParser(description="Scrape detailed device info from deviceinfohw.ru")
    parser.add_argument('--pages', type=int, default=1, help='Number of index pages to scrape (0 for all)')
    parser.add_argument('--output', type=str, default='devices.json', help='Output JSON file')
    parser.add_argument('--delay', type=float, default=0.5, help='Delay between requests in seconds to avoid rate limiting')
    args = parser.parse_args()

    base_url = "https://www.deviceinfohw.ru/devices/index.php"
    req_headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    all_devices = []
    page = 1
    
    while True:
        if args.pages > 0 and page > args.pages:
            break
            
        print(f"\nScraping index page {page}...")
        url = f"{base_url}?page={page}"
        try:
            item_links = get_item_links_from_page(url, req_headers)
            if not item_links:
                print("No more items found on this index page. Stopping.")
                break
                
            print(f"Found {len(item_links)} devices on page {page}.")
            
            for index, item_url in enumerate(item_links, start=1):
                print(f"  [{index}/{len(item_links)}] Scraping {item_url} ...")
                device_data = scrape_item_page(item_url, req_headers)
                if device_data:
                    all_devices.append(device_data)
                
                time.sleep(args.delay)
                
            page += 1
            
        except Exception as e:
            print(f"Error scraping index page {page}: {e}")
            break

    print(f"\nSuccessfully scraped {len(all_devices)} detailed devices in total.")
    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump(all_devices, f, ensure_ascii=False, indent=4)
    print(f"Data saved to {args.output}")

if __name__ == "__main__":
    main()
