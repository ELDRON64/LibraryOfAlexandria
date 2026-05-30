# fetch file from https://downloads.s3.cardmarket.com/productCatalog/priceGuide/price_guide_1.json
# and update prices
from tqdm import tqdm
import requests
from datetime import datetime
import os

from Lib.Collection import *

Games = {
    'Magic' : 1,
    'Yugioh' : 3,
    'Pokémon' : 6,
    'Riftbound' : 22,
    'Onepiece' : 18,
    'Lorcana' : 19
}

path = lambda x=str : f'https://downloads.s3.cardmarket.com/productCatalog/priceGuide/price_guide_{Games[x.capitalize()]}.json'

Game = 'Magic'
url = path ( Game )

filepath = f'Data/CardMarket/Carmarket_{Game}_{datetime.today().strftime('%Y-%m-%d')}.json'
latestpath = f'Data/CardMarket/Carmarket_{Game}.json'

## make sure only one update per Day
if os.path.isfile ( filepath ):
	print ( f'Carmarket for {Game} up to date' )
	exit ( )

print ( f'Updating prices for {Game}' )

# Streaming, so we can iterate over the response.
response = requests.get(url, stream=True)

# Sizes in bytes.
total_size = int(response.headers.get("content-length", 0))
block_size = 1024

with tqdm(total=total_size, unit="B", unit_scale=True) as progress_bar:
	with open(filepath, "wb") as file:
		with open(latestpath, "wb") as file2:
			for data in response.iter_content(block_size):
				progress_bar.update(len(data))
				file.write(data)
				file2.write(data)

if total_size != 0 and progress_bar.n != total_size:
	raise RuntimeError("Could not download file")

print ( 'Fetched price data' )

cok = Collection ( )
cok.update ( )
cok.dump ( )

