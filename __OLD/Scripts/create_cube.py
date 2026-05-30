import card_manager
import fetch

class Set:
	def __init__ ( self, Datasets_path = ['DataSets/DataSet.json', 'DataSets/linker.json', 'DataSets/Carmarket.json'] ):
		self.info = fetch.DataSet ( Datasets_path[2] )
		self.info.load ( Datasets_path[:2] )
	
	def print_set ( self, set, cn, path, ratios = 
		      {'mythic':1,'rare':1,'uncommon':3,'common':6} ):
		stor = card_manager.Storage ( )

		for i in range ( 1,cn+1 ):
			name = fetch.form.format_name ( set, str (i) )
			stor.add ( name, ratios[self.info[name]['rarity']],0 )

		stor.dump ( path )


if __name__ == '__main__':
	a = Set ( )
	a.print_set ( 'ECL', 268, 'Storage/ECL_CUBE_REQ.json' )
