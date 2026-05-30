import Scripts.fetch as F
import Scripts.card_manager as S
import os

## file postions
card_info_locations = ['DataSets/DataSet.json', 'DataSets/Linker.json']
card_storage_location = "Dump.json"

## load files
card_info = F.DataSet ( )
card_info.load ( card_info_locations )

card_storage = S.Storage ( )
card_storage.load ( card_storage_location )

i = 0

for card in card_storage.Cards:
	print ( card, card_storage[card]['count'], card_storage[card]['foil'], card_info[card]['name']['it'] )

	if i == 5:
		# input ( )
		i = 0
		# os.system ( 'clear' )
	
	i+=1

price = sorted ( card_storage.Cards, key=lambda x : card_info[x]['prices'][x]['cardmarket']['low'] )

print ( '''
--------------------------------
-------- price ordering --------
--------------------------------
''' )
total = 0
for x in price:
	print ( x, card_storage[x]['count'], card_storage[x]['foil'], card_info[x]['name']['it'],card_info[x]['prices'][x]['cardmarket']['low'] )
	total += card_info[x]['prices'][x]['cardmarket']['low']

print ( f'''
--------------------------------
---------- total {total:.2f} ----------
--------------------------------
''' )