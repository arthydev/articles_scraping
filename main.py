import asyncio
import time
from logger import logger
from crawler import Crawler

async def main():
    logger.info("Starting Willo Article Scraper")
    start_time = time.time()
    
    crawler = Crawler()
    stats = await crawler.run()
    
    if not stats:
        return
        
    end_time = time.time()
    total_time = end_time - start_time
    avg_time = total_time / stats["total_extracted"] if stats["total_extracted"] > 0 else 0
    
    print("\n" + "="*40)
    print("SCRAPING COMPLETED")
    print("="*40)
    print(f"Total found:      {stats['total_found']}")
    print(f"Total extracted:  {stats['total_extracted']}")
    print(f"Total ignored:    {stats['total_ignored']}")
    print(f"Total errors:     {stats['total_errors']}")
    print(f"Total time:       {total_time:.2f} seconds")
    print(f"Avg time/article: {avg_time:.2f} seconds")
    print("="*40 + "\n")

if __name__ == "__main__":
    asyncio.run(main())
