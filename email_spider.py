import scrapy
import csv
from scrapy.linkextractors import LinkExtractor
from scrapy.spiders import CrawlSpider, Rule

class EmailSpider(CrawlSpider):
    name = 'emailspider'
    custom_settings = {
        'LOG_LEVEL': 'ERROR',  # Suppress log output
    }

    def start_requests(self):
        csv_path = getattr(self, 'csv', 'urls.csv')  # Default CSV file path is 'urls.csv'
        with open(csv_path, 'r', newline='') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                url = row.get('url', '').strip()
                if url:
                    yield scrapy.Request(url=url, callback=self.parse, meta={'row': row})

    def parse(self, response):
        email_extractor = scrapy.Selector(text=response.text).re(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')
        emails = set(email_extractor)

        if not emails:
            contact_us_link = self.find_contact_us_link(response)
            if contact_us_link:
                contact_us_page_url = response.urljoin(contact_us_link)
                yield scrapy.Request(url=contact_us_page_url, callback=self.parse_contact_us, meta=response.meta)
            else:
                yield {
                    'url': response.url,
                    'Email': '',
                }
        else:
            row = response.meta['row']
            row['Email'] = ', '.join(emails)
            yield row

    def parse_contact_us(self, response):
        email_extractor = scrapy.Selector(text=response.text).re(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')
        emails = set(email_extractor)
        row = response.meta['row']

        if emails:
            row['Email'] = ', '.join(emails)
        else:
            row['Email'] = ''

        yield row

    def find_contact_us_link(self, response):
        contact_us_links = response.xpath("//a[contains(translate(., 'CONTACTUS', 'contactus'), 'contactus') or contains(translate(., 'CONTACT', 'contact'), 'contact')]/@href").extract()
        for link in contact_us_links:
            if link.startswith('http') or link.startswith('www'):
                return link
        return None
