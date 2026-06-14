from Lib.Collection import *
import requests
from tqdm import tqdm
import os

def FetchImageMagic ( SetName, data:DataSet, art_crop = False ):
	url = data[SetName][ 'art_crop' if art_crop else 'images' ][SetName]
	filepath = f'Data/Images/Magic/{'C ' if art_crop else ''}{SetName}.png'

	if os.path.isfile ( filepath ):
		return filepath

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

def FetchImage ( game = 'magic', *args ):
	match game:
		case 'magic':
			FetchImageMagic ( *args )