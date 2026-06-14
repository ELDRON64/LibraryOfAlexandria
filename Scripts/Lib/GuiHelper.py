import requests
import os
from tqdm import tqdm

def GetSetIcon ( card_name = 'BLB 0100', game = 'magic' ):
	Set = card_name.split(' ')[0]
	filepath = f'Data/Images/Magic_Sets/{Set}.svg'

	if os.path.isfile ( filepath ):
		return filepath
	
	headers = {
		"User-Agent": "Collection Manager/1.1"
	}
	url = requests.get ( 
		f'https://api.scryfall.com/sets/{Set}',
		headers=headers
	).json ( ) ['icon_svg_uri']

	print ( f'fetching {url}' )
	response = requests.get(url, stream=True)

	# Sizes in bytes.
	total_size = int(response.headers.get("content-length", 0))
	block_size = 1024

	with tqdm(total=total_size, unit="B", unit_scale=True) as progress_bar:
		with open(filepath, "wb") as file:
			for data in response.iter_content(block_size):
				progress_bar.update(len(data))
				file.write(data)

	if total_size != 0 and progress_bar.n != total_size:
		raise RuntimeError("Could not download file")

	print ( 'Fetched image data' )
	return filepath




def GetCardColor ( card_name, game ):
	## retuns the color of the card and the color of the text as ( text, background )	
	return ( 'black','white' )