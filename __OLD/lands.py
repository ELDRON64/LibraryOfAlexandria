import Scripts.fetch as F
import Scripts.card_manager as S
import os

## file postions
card_info_locations = ['DataSets/DataSet.json', 'DataSets/Linker.json']
card_storage_location = "Storage/Boxes/Storage BLB Lands.json"

## load files
card_info = F.DataSet ( )
card_info.load ( card_info_locations )

card_storage = S.Storage ( )
card_storage.load ( card_storage_location )

land_per_type = 5

with open ( 'lands.cardm', 'w' ) as f:
	for i in range (262,282):
		card = f'BLB 0{i}'
		count = land_per_type - card_storage[card]['count']
		if count <= 0:
			continue
		f.write ( f'{count} {card_info[card]['name']['en']} (v.{(int(card[-2:]) - 2) % 4 + 1}) (Bloomburrow)\n')
