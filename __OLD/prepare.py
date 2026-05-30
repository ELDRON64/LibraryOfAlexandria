## GET collections to sell
## MERGE them
## ORDER by SET, PRICE
## PRINT 2 files in carmarket format

import Scripts.collection as C

Collection = C.Collection ( 'Sell Collection.json' )

set = input ( 'Insert first Storage location: ' )
set_list = []
while set != '':
	try:
		Collection.add_storage ( [ [set, f'Storage/Boxes/Storage {set}.json' ] ] )
		set_list.append ( set )
	except FileNotFoundError:
		print ( f'Collection "Storage/Boxes/Storage {set}" not found')

	set = input ( 'Insert Storage location: ' )

Collection.merge ( set_list, 'Storage/Merged.json', "MERGED" )
Collection.valutate ( "MERGED" )
Collection.print ( 'MERGED' )

