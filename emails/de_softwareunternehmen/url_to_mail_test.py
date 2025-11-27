import asyncio
import math
import aiohttp
import os
import glob
import re
from concurrent.futures import ThreadPoolExecutor
from pyppeteer import launch
from pyppeteer_stealth import stealth
from datetime import datetime
import time
import logging
from urllib.parse import urljoin, urlparse
from typing import List, Optional, Set

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


# Configuration
CONFIG = {
    "max_email_workers": 10,
    "timeout": 30000,
    "headless": True
}

# Contact-related keywords for finding email addresses
CONTACT_KEYWORDS = [
    'contact', 'kontakt', 'impressum', 'imprint', 'about', 'über-uns',
    'message', 'nachricht', 'write', 'schreiben', 'email', 'e-mail',
    'mail', 'get-in-touch', 'reach', 'connect', 'anfrage'
]

GLOBAL_PROCESSED_URLS = []
try:
    GLOBAL_PROCESSED_URLS = [line.strip() for line in open('processed_urls.txt')]
except Exception as e:
    print(f'no processed txt found')

print(f"GLOBAL_PROCESSED_URLS: {len(GLOBAL_PROCESSED_URLS)}")
print("GLOBAL_PROCESSED_URLS")
print(GLOBAL_PROCESSED_URLS)
# time.sleep(77)
print("zz")
def is_already_processed(url, processed_urls):
    """Check if URL was already processed"""
    if not os.path.exists(processed_urls):
        return False
    
    try:
        with open(processed_urls, 'r', encoding='utf-8') as f:
            processed_urls = [line.split('|')[0].strip() for line in f if line.strip()]
            return url in processed_urls
    except:
        return False


async def extract_emails(page) -> List[str]:
    """Extract email addresses from the page"""
    try:
        content = await page.content()
        # Regex pattern for email addresses
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, content)
        
        # Filter out common false positives and exclude png/jpg
        filtered_emails = []
        for email in emails:
            email_lower = email.lower()
            # Check for excluded domains and image file extensions anywhere in the email
            if not any(domain in email_lower for domain in ['example.com', 'domain.com', 'email.com']) \
               and 'png' not in email_lower \
               and 'jpg' not in email_lower:
                filtered_emails.append(email)
        
        return list(set(filtered_emails))  # Remove duplicates
    except Exception as e:
        logger.error(f"Error extracting emails: {e}")
        return []

async def extract_contact_links(page) -> List[str]:
    """Extract contact-related links"""
    contact_links = []
    
    try:
        links = await page.querySelectorAllEval('a', '''elements => elements.map(el => ({
            href: el.href,
            text: el.innerText.toLowerCase(),
            class: el.className.toLowerCase(),
            id: el.id.toLowerCase()
        }))''')
        
        for link in links:
            href = link['href']
            if not href or href.startswith(('javascript:', 'mailto:', 'tel:', '#')):
                continue
            
            try:
                absolute_url = urljoin(page.url, href)
                parsed_url = urlparse(absolute_url)
                
                if not parsed_url.scheme.startswith('http'):
                    continue
                
                url_path = parsed_url.path.lower()
                link_text = link['text']
                link_class = link['class']
                link_id = link['id']
                
                combined_text = f"{url_path} {link_text} {link_class} {link_id}"
                
                # Check for contact keywords
                for keyword in CONTACT_KEYWORDS:
                    if (keyword in url_path or 
                        keyword in link_text or 
                        keyword in link_class or
                        keyword in link_id):
                        contact_links.append(absolute_url)
                        break
            except:
                continue
    
    except Exception as e:
        logger.error(f"Error extracting contact links: {e}")
    
    return contact_links

def select_top_contact_links(links: List[str], max_links=5) -> List[str]:
    """Select the top most likely contact links"""
    if not links:
        return []
    
    # Remove duplicates while preserving order
    seen = set()
    unique_links = []
    for link in links:
        if link not in seen:
            seen.add(link)
            unique_links.append(link)
    
    # Prioritize links with specific contact-related paths
    priority_patterns = [
        '/contact', '/kontakt', '/impressum', '/imprint', 
        '/about', '/uber-uns', '/email', '/mail'
    ]
    
    prioritized_links = []
    other_links = []
    
    for link in unique_links:
        link_lower = link.lower()
        is_priority = any(pattern in link_lower for pattern in priority_patterns)
        
        if is_priority:
            prioritized_links.append(link)
        else:
            other_links.append(link)
    
    # Combine prioritized links with other links
    result_links = prioritized_links + other_links
    return result_links[:max_links]

async def find_email_address(page, url) -> tuple:
    """Find email address by searching main page and contact links"""
    visited_urls = set()
    
    async def search_page_for_emails(current_url):
        """Search a specific page for email addresses"""
        if current_url in visited_urls:
            return None
        visited_urls.add(current_url)
        
        try:
            logger.info(f"🔍 Searching: {current_url}")
            await page.goto(current_url, {'waitUntil': 'networkidle2', 'timeout': 30000})
            await asyncio.sleep(3)  # Wait for page to fully load
            
            # Look for email addresses
            emails = await extract_emails(page)
            if emails:
                best_email = emails[0]  # Take first email found
                logger.info(f"📧 Found email: {best_email}")
                return best_email
            
            return None
            
        except Exception as e:
            logger.error(f"🚨 Error processing {current_url}: {str(e)}")
            return None
    
    # Step 1: Search main page first
    email = await search_page_for_emails(url)
    if email:
        return email, "email"
    
    # Step 2: If no email on main page, find and search contact links
    try:
        await page.goto(url, {'waitUntil': 'networkidle2', 'timeout': 30000})
        await asyncio.sleep(3)
        
        contact_links = await extract_contact_links(page)
        top_contact_links = select_top_contact_links(contact_links, 5)
        
        logger.info(f"🔗 Found {len(top_contact_links)} contact links to search")
        
        # Search each contact link for emails
        for i, contact_link in enumerate(top_contact_links, 1):
            logger.info(f"📋 Searching contact link {i}/{len(top_contact_links)}: {contact_link}")
            email = await search_page_for_emails(contact_link)
            if email:
                return email, "email"
            
            # Small delay between requests
            if i < len(top_contact_links):
                await asyncio.sleep(1)
        
        logger.info("❌ No email address found after searching all contact links")
        return "?", "not_found"
        
    except Exception as e:
        logger.error(f"🚨 Error processing main page {url}: {str(e)}")
        return "?", "error"

async def process_url_batch(url_batch, batch_id):
    """Process a batch of URLs with a dedicated browser instance"""
    browser = await launch(
        headless=CONFIG["headless"],
        args=[
            "--no-sandbox",
            "--disable-setuid-sandbox",
            "--disable-blink-features=AutomationControlled",
            "--disable-dev-shm-usage"
        ],
        executablePath=r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    )
    
    try:
        page = await browser.newPage()
        await page.setViewport({'width': 1366, 'height': 768})
        await stealth(page)
        await page.setUserAgent('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
        
        processed_count = 0
        found_count = 0
        not_found_count = 0


        for i, url in enumerate(url_batch, 1):
            # Skip if already processed
            if url in GLOBAL_PROCESSED_URLS:
                logger.info(f"⏭️ Skipping already processed: {url}")
                continue
            
            logger.info(f"📊 Batch {batch_id}: {i}/{len(url_batch)}")
            logger.info(f"🌐 Processing: {url}")
            
            # Find email address
            result_email, result_type = await find_email_address(page, url)
            
            # Save result
            if result_email != "?" and not 'png' in result_email:
                found_count += 1
                with open("mails_found.txt", "a", encoding='utf-8') as f:
                    f.write(f"{result_email}\n")
            else:
                not_found_count += 1
                with open("not_found.txt", "a", encoding='utf-8') as f:
                    f.write(f"{url}\n")

            processed_count += 1
            with open("processed_urls.txt", "a", encoding='utf-8') as f:
                f.write(f"{url}\n")
            
            
            # Small delay between sites
            if i < len(url_batch):
                await asyncio.sleep(2)
        
        logger.info(f"✅ Batch {batch_id} complete: Processed {processed_count}! found: {found_count}! not found: {not_found_count}")
        return processed_count, found_count
        
    finally:
        await browser.close()

async def run_email_extraction():

    logger.info(f"starting url to mail ...")


    folder_path = './txts'
    combined = [open(os.path.join(folder_path, f)).read() for f in os.listdir(folder_path) if f.endswith('.txt')]

    # print(combined)
    urls = [url for cu in combined for url in cu.split('\n') if url.strip()]

    # print(urls)
    print(f"{len(urls)} (doppelt)")


    unique_urls = list(dict.fromkeys(urls))
    # print(no_double_urls)
    print(len(unique_urls))

    logger.info(f"Found {len(unique_urls)} urls")

    
    logger.info(f"Total unique URLs to process: {len(unique_urls)}")
    
    if not unique_urls:
        logger.info("No URLs found to process!")
        return 0, 0
    
    output_ts = datetime.now().strftime("%Y-%m-%d-%H-%M-%S")

    
    # Split URLs into batches for parallel processing

    batch_size = math.ceil(len(unique_urls) / CONFIG["max_email_workers"])
    url_batches = [urls[i:i + batch_size] for i in range(0, len(urls), batch_size)]
    
    logger.info(f"Split {len(unique_urls)} URLs into {len(url_batches)} batches for parallel processing")
    
    # Create tasks for each batch
    tasks = []
    for i, batch in enumerate(url_batches):
        task = process_url_batch(batch, i)
        tasks.append(task)
    
    # Run batches in parallel with semaphore to limit concurrent browsers
    semaphore = asyncio.Semaphore(CONFIG["max_email_workers"])
    
    async def bounded_process(batch_id, batch):
        async with semaphore:
            return await process_url_batch(batch, batch_id)
    
    # Create bounded tasks
    bounded_tasks = [bounded_process(i + 1, batch) for i, batch in enumerate(url_batches)]
    
    # Execute all batches in parallel
    start_time = time.time()
    results = await asyncio.gather(*bounded_tasks)
    end_time = time.time()
    
    # Calculate totals
    total_processed = sum(result[0] for result in results)
    total_found = sum(result[1] for result in results)
    
    logger.info(f"\n🎉 Email extraction complete!")
    logger.info(f"⏱️  Time taken: {end_time - start_time:.2f} seconds")
    logger.info(f"✅ Total processed: {total_processed} URLs")
    logger.info(f"✅ Found emails: {total_found}")
    
    return total_processed, total_found

async def main():
    """Main function that runs city scraping first, then email extraction"""
    try:
        # Step 1: Run city scraping in parallel
        logger.info("🚀 Starting parallel city scraping phase...")
        total_processed, total_found = await run_email_extraction()
        
        logger.info(f"🎊 All tasks completed! Processed {total_processed} URLs, found {total_found} emails")
            
    except Exception as e:
        logger.error(f"💥 Unexpected error in main: {e}")
    except KeyboardInterrupt:
        logger.info("⏹️ Process interrupted by user")

if __name__ == "__main__":
    asyncio.run(main())