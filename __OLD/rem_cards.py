import Scripts.fetch as F
import Scripts.card_manager as S

## file postions
card_info_locations = ['DataSets/DataSet.json', 'DataSets/Linker.json']
card_storage_location = "Storage/Storage BLB2.json"

## load files
card_info = F.DataSet ( )
card_info.load ( card_info_locations )

card_storage = S.Storage ( )
card_storage.load ( card_storage_location )

active_set = ''

while ( True ):
	set = input ( 'Set / Number: ' )
	num = 0

	try:
		int (set[0]) ## check if a number
		num = set
		set = active_set
	except ValueError: ## set name so ask for number
		num = input ( 'Number: ' )
		if num == '': ## no number
			break
	except IndexError: ## emty field
		break
	
	active_set = set
	card = card_storage.remove ( set, num )
	try:
		print ( f'\tAdded {card} "{card_info[card]['name']['it']}"')
		print ( f'\tHave {card_storage[card]['count']} of that {card_storage[card]['foil']} foil')
		print ( f'\tValue {( card_storage[card]['count'] - card_storage[card]['foil'] )*card_info[card]['prices'][card]['eur']} and {card_storage[card]['foil']*card_info[card]['prices'][card]['eur_foil']} of foils' )

	except KeyError:
		print ( card )
	
	
	

## save files
card_info.dump ( card_info_locations )
card_storage.dump ( card_storage_location )
