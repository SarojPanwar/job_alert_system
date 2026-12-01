import logging
from companies.models import Company
from jobs.services import JobService
from scraper.factory import ScraperFactory

logger = logging.getLogger(__name__)
class ScraperOrchestrator:
     def run(self):
        companies = Company.objects.filter(is_active=True)

        logger.info(
            "Starting job scraping for %d companies",
            companies.count()
        )

        for company in companies:
            logger.info(
                "Starting scraper for %s",
                company.name
            )

            try:
                scraper = ScraperFactory.get_scraper(company)
                jobs = scraper.scrape(company)

                if not jobs:
                    logger.warning(
                        "No jobs returned for %s. Skipping deactivation.",
                        company.name
                    )
                    continue

                scrape_result = JobService.save_jobs(company, jobs)

                scraped_hashes = scrape_result["scraped_hashes"]

                deactivated_count = JobService.deactivate_missing_jobs(
                    company,
                    scraped_hashes
                )

                logger.info(
                    "Scraping summary for %s | Scraped: %d | "
                    "New: %d | Updated: %d | Deactivated: %d | "
                    "Notifications: %d",
                    company.name,
                    len(jobs),
                    scrape_result["created_count"],
                    scrape_result["updated_count"],
                    deactivated_count,
                    scrape_result["notification_count"]
                )

            except Exception:
                logger.exception(
                    "Failed to scrape %s",
                    company.name
                )

        logger.info("Job scraping completed")
   