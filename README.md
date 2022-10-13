# Usage Instructions

Make sure you have list.xlsx in the products directory that contains the 
list of products name.

## Setup

```shell
pip install -r requirements.txt
```

### Scrape from Bizbazar
```commandline
scrapy crawl bizbazar -a query=Sari
```