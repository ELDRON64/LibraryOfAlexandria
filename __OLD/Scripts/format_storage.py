import card_manager
import fetch

def format_collection_carmarket ( storage, output, Datasets_path = ['DataSets/DataSet.json', 'DataSets/linker.json', 'DataSets/Carmarket.json']  ):
	with open ( output, 'w' ) as f:
		SS = card_manager.Storage (storage).Cards
		FF =fetch.DataSet ( Datasets_path[2] )
		FF.load ( Datasets_path[:2] )

		for CC in SS:
			f.write ( f'{SS[CC]['count']} {FF[CC]['name']['en']}\n')

if __name__ == '__main__':
	format_collection_carmarket ( 'Storage/To Buy.json', 'cardm')