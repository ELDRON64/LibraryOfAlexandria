import Scripts.fetch as F
import Scripts.card_manager as S

## file postions
card_info_locations = ['DataSets/DataSet.json', 'DataSets/Linker.json']
setttt = input ('Set: ')
card_storage_location = f"Storage/Boxes/Storage {setttt}.json"
print ( f'opening Set: {setttt}')
# card_storage_location = f"Storage/ECL_CUBE_REQ.json"

## load files
card_info = F.DataSet ( 'DataSets/Carmarket.json' )
card_info.load ( card_info_locations )

card_storage = S.Storage ( )
card_storage.load ( card_storage_location )

## get biggest hits
treshold = 0.0
bulk_value = 0.02

## carmarket prices
price_types = [ "avg", "low", "trend", "avg1", "avg7", "avg30" ]
price_types_foil = [ "avg-foil", "low-foil", "trend-foil", "avg1-foil", "avg7-foil", "avg30-foil" ]

trades = []
ValueSet = { }
Value = { "avg":0, "low":0, "trend":0, "avg1":0, "avg7":0, "avg30":0 }
Value_foil = { "avg-foil":0 , "low-foil":0 , "trend-foil":0 , "avg1-foil":0 , "avg7-foil":0 , "avg30-foil":0 }
Bulk = 0
total = 0
total_foil = 0
for card in card_storage.Cards:
	total += card_storage[card]['count']
	total_foil += card_storage[card]['foil']
	if ( card_storage[card]['count'] - card_storage[card]['foil'] != 0 ):
		for price_type in price_types: ## non foil pricing
			try:
				card_info [card] ['prices'][card]['cardmarket'][price_type]
			except TypeError:
				print ( card )
				continue

			p = 0
			if card_info [card] ['prices'][card]['cardmarket'][price_type] == None:
				print ( 'none value on ', card, price_type )
				p = card_info [card] ['prices'][card]['cardmarket']['low']
			else:
				p = card_info [card] ['prices'][card]['cardmarket'][price_type]

			if p < treshold:
				Bulk += card_storage[card]['count'] - card_storage[card]['foil']
			else:
				price = ( card_storage[card]['count'] - card_storage[card]['foil'] ) * p

				try:
					ValueSet [ card[:3] ][ price_type ] += price
				except:
					try:
						ValueSet [ card[:3] ][ price_type ] = price
					except:
						ValueSet [ card[:3] ] = {}
						ValueSet [ card[:3] ][ price_type ] = price
			Value [ price_type ] += price
	else:
		pass

	if ( card_storage[card]['foil'] == 0 ):
		continue

	for price_type in price_types_foil: ## foil pricing
		try:
			card_info [card] ['prices'][card]['cardmarket'][price_type]
		except TypeError:
			print ( card )
			continue

		p = 0
		if card_info [card] ['prices'][card]['cardmarket'][price_type] == None:
			print ( 'none value on ', card, price_type )
			p = card_info [card] ['prices'][card]['cardmarket']['low']
		else:
			p = card_info [card] ['prices'][card]['cardmarket'][price_type]

		if p < treshold:
			Bulk += card_storage[card]['foil']
		else:
			price = card_storage[card]['foil'] * p

			try:
				ValueSet [ card[:3] ][ price_type ] += price
			except:
				try:
					ValueSet [ card[:3] ][ price_type ] = price
				except:
					ValueSet [ card[:3] ] = {}
					ValueSet [ card[:3] ][ price_type ] = price
		Value_foil [ price_type ] += price


			
	trades.append ( [ str(card_storage[card]['count']),'"' + card_info[card]['name']['en'] + '"', card[:3], str(int(card[4:])) ] )#, card_info[card]['prices'][card]['cardmarket'].removesuffix('&utm_campaign=card_prices&utm_medium=text&utm_source=scryfall').removesuffix('&referrer=scryfall') ] )
	
	# print ( f'{card} : { ( card_info[card]['prices'][card]['eur'] ):.2f} & { card_info[card]['prices'][card]['eur_foil']:.2f} foil : n° {card_storage[card]['count']}  {card_info[card]['name']['en']}' )

ValueSets = sorted ( ValueSet, key=lambda x : ValueSet [ x ] [ 'low' ] )
for x in ValueSets:
	print ( x, ':')
	for type in ValueSet[x]:
		print ( f'\t{type} :\t{ValueSet[x][type]:.2f}' )

print ( "Value Total" )
for type in Value:
	print ( f'\t{type} :\t{Value[type]:.2f}' )

print ( "Value Foil Total" )
for type in Value_foil:
	print ( f'\t{type} :\t{Value_foil[type]:.2f}' )

with open ( 'Storage/Trade TT.csv', 'w' ) as f:
	f.write ( 'count, name, set, "collector number"\n' )
	for trade in trades:
		f.write ( ', '.join ( trade ) + '\n' )

print ( "total cards", total )
print ( "total foil cards", total_foil )

def val ( x ):
	key = card_info[x]['prices'][x]['cardmarket']['avg']

	if ( key == None ):
		key = card_info[x]['prices'][x]['cardmarket']['avg-foil']

	return -key

top_cards = sorted ( card_storage.Cards, key=val )
print ( "Top 10 Cards" )
for i in range ( 0,min (10,len(top_cards)) ):
	print ( f'{i}: {card_storage[top_cards[i]]['count']} at {-val(top_cards[i]):.2f} eatch {card_info[top_cards[i]]['name']['en']}')

card_info.dump ( card_info_locations )