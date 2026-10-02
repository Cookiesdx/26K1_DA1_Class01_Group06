from .client import HTTPClient
from .rss import RSSBrowser
from .scraper import ArticleScraper
from .storage import ArticleStorage
from .crawler import VNExpressCrawler



def main():

    client = HTTPClient()

    rss = RSSBrowser(
        client
    )

    scraper = ArticleScraper(
        client
    )

    storage = ArticleStorage()


    crawler = VNExpressCrawler(
        rss,
        scraper,
        storage
    )


    files = crawler.crawl_all()


    print(
        f"Total saved: {len(files)}"
    )



if __name__ == "__main__":
    print("\nWhat would you like to do?")
    print("0. Exit")
    print("1. Continue")
    print("2. Change variable")

    choice = input("Enter your choice: ").strip()

    if choice == "0":
        print("Exiting...")
        exit
    elif choice == "1":
        main()
    elif choice == "2":
        # Change the variable here
        pass
    else:
        print("Invalid choice. Please enter 0, 1, or 2.")
        exit
