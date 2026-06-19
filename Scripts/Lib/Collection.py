from Lib.Storage import *
from Lib.DataSet_Magic import *
import json
import copy

class StorageEncoder ( json.JSONEncoder ):
	def default(self, o):
		if isinstance ( o, Storage ):
			return o.get_path ( )
		return super().default(o)
	
class Collection :
	# gets path from nik
	format_storage_path = lambda self, nik, game : f'Data/Storage/{game}/Storage {nik}.json'
	bulk_treshold = 0.0

	def __init__ ( 
			self, 
			path = 'Data/Storage/Collection.json', 
			datasetpath = [	'Data/DataSets/DataSet_Magic.json',
		  			'Data/DataSets/Linker_Magic.json', 
		  			'Data/CardMarket/Carmarket_Magic.json' 
			] 
		):
		self.Storages = { }
		self.path = path
		self.CardInfo = DataSet ( datasetpath[2] )
		self.CardInfo.load ( datasetpath )
		self.load ( )

	def new_storage ( self, nik, game ) -> None:
		new_s = Storage ( self.format_storage_path ( nik, game ) )
		new_s.dump ( )
		self.Storages [ nik ] = new_s

	@staticmethod
	def get_storages_names ( path = 'Data/Storage/Collection.json' ):
		try:
			with open ( path, 'r' ) as f:
				temp = json.load ( f ) ## nead to load storage objekts
				return temp.keys ( )
		except FileNotFoundError:
			print ( 'NOT FOUND ERROR' )
			return 1

	def get_storage ( self, nik ) -> Storage:
		try:
			return self.Storages [ nik ]
		except KeyError:
			# new storage
			self.add_storage ( nik )
			return self.Storages [ nik ]

	# input formats are 
	# -1 str 'nik' -> path = 'Storage {nik}.json'
	# -2 list[str] ['nik',...] -> path = 'Storage {nik}.json'
	# -3 list[list[str]] [['nik', 'path'],...]
	# -4 mixed 2 and 3 are allowed ['nik',['nik','path'],...] 
	def add_storage ( self, paths = [] ):		
		print ( paths )

		if type ( paths ) == type ( '' ):
			self.Storages [paths] = Storage ( self.format_storage_path(paths,'Magic') )
		elif type ( paths ) == type ( [] ):
			for path in paths:
				if type ( path ) == type ( '' ):
					self.Storages [path] = Storage ( self.format_storage_path(path,'Magic') )
				elif type ( path ) == type ( [] ) and len ( path ) == 2:
					self.Storages [path[0]] = Storage ( path[1] )
				else:
					print ( f'Item {path} not valid' )

		else:
			print ( "Path type not supported", type ( paths ), paths )
		
		print ( self.Storages )

	def dump ( self, ovveride_storage = True ):
		try:
			with open ( self.path, 'w' ) as f:
				json.dump ( self.Storages, f, cls=StorageEncoder, indent=8 )
		except FileExistsError or FileNotFoundError:
			print ( 'FILE ERROR' )
			return 1
		
		if ( ovveride_storage ):
			for sto in self.Storages:
				self.Storages[sto].dump ( )

			self.CardInfo.dump ( )
		return 0
	
	def load ( self ):
		try:
			with open ( self.path, 'r' ) as f:
				temp = json.load ( f ) ## nead to load storage objekts
				for store in temp:
					self.Storages [ store ] = Storage ( temp[store] )
				print ( 'r', self.Storages )
		except FileNotFoundError:
			print ( 'NOT FOUND ERROR' )
			return 1
		return 0

	def __valutate ( self, nik ):
		Value = { "avg":0, "low":0, "trend":0, "avg1":0, "avg7":0, "avg30":0, "avg-foil":0 , "low-foil":0 , "trend-foil":0 , "avg1-foil":0 , "avg7-foil":0 , "avg30-foil":0 }
		Bulk = { "avg":0, "low":0, "trend":0, "avg1":0, "avg7":0, "avg30":0, "avg-foil":0 , "low-foil":0 , "trend-foil":0 , "avg1-foil":0 , "avg7-foil":0 , "avg30-foil":0 }

		for card in self.Storages[nik].Cards:
			for type in Value:
				## check for price existance
				try:
					self.CardInfo [card] ['prices'][card][type]
				except TypeError:
					print ( card )
					continue

				is_foil = type.find ( 'foil' ) != -1
				count = ( self.Storages[nik][card]['foil'] if is_foil else self.Storages[nik][card]['count'] - self.Storages[nik][card]['foil'] )

				if ( count == 0 ):
					continue

				## get price type if not existant go to low or low-foil
				p = 0
				if self.CardInfo [card] ['prices'][card][type] == None:
					print ( 'none value on ', card, type )
					p = self.CardInfo [card] ['prices'][card][ ( 'low-foil' if is_foil else 'low' ) ]
				else:
					p = self.CardInfo [card] ['prices'][card][type]

				if p == None:
					print ( card, "no known price for this card in ", is_foil, type )
					continue

				if ( p > self.bulk_treshold ):
					Value[type] += p*count
				else:
					Bulk[type] += count
					
		
		return ( Value, Bulk )

	def topValueCards ( self, nik, n ):
		sorted_storage = sorted ( self.Storages [nik].Cards, key=lambda x : - self.CardInfo[x]['prices'][x]['low'] )
		Top = [ ]
		for i in range ( 0,n ):
			try:
				Top.append ( sorted_storage[i] )
			except IndexError:
				break
		return Top

	def valutate ( self, nik = 0 ):
		SetData = []
		if nik == 0:
			## valutate all
			Value = { }
			for set in self.Storages:
				V = self.__valutate ( set )

		else: 
			## valutate Collection
			Value,Bulk = self.__valutate ( nik )
			pass

		## Print Data

		print ( "Value Total" )
		for type in Value:
			print ( f'\t{type} :\t{Value[type]:.2f}' )
		
		print ( "Bulk Total" )
		for type in Value:
			print ( f'\t{type} :\t{Value[type]:.0f}' )

	def merge ( self, Storages = [ ], destination = "", name = "" ):
		new_collection = card_manager.Storage ( destination )
		new_collection.Cards = {}

		for stor in Storages:
			s = self.Storages [ stor ].Cards

			for card in s:
				new_collection.add ( card, s[card]['count'], s[card]['foil'] )
		
		if name != "":
			self.Storages [name] = new_collection
		new_collection.dump ( )

	def diff ( self, Storages = [ ], destination = "" ):
		diff = copy.deepcopy ( self.Storages [ Storages[0] ] )

		for S in Storages[1:]:
			s = self.Storages [ S ].Cards

			for c in s:
				d = diff.remove ( c, s[c]['count'], s[c]['foil'], True ) 
				if d != c:
					print ( d )
				Sc = self.Storages [ Storages[0] ][c]['count']
				Di = diff[c]['count']
				print ( c, Sc ,s[c]['count'], Di, ( 'true' if Di == Sc - s[c]['count'] else 'false ') )
					
		if type ( destination ) == type ( str ):
			diff.dump ( destination )
		else:
			diff.dump ( destination[1] )
			self.Storages [ destination[0] ] = diff

			print ( diff 
	  )

	def cube_duplicates ( self, storage, ratios = 
		      {'mythic':1,'rare':1,'uncommon':3,'common':6} ):
		dup = card_manager.Storage ( '' )
		S = self.Storages [ storage ].Cards

		for card in S:
			print ( card )
			r = self.CardInfo [ card ]['rarity']
			if ratios[r] < S[card]['count']:
				dup.add ( card, S[card]['count'] - ratios[r],0 )

		dup.dump ( 'Dump.json' )

	def print ( self, nik, destinations = ['price.cmarket', 'set.cmarket'] ):
		sorted_order = sorted ( self.Storages[nik].Cards, key=lambda x : -(
			self.CardInfo[x]['prices'][x]['cardmarket']['low'] if 
			self.CardInfo[x]['prices'][x]['cardmarket']['low'] != None else
			self.CardInfo[x]['prices'][x]['cardmarket']['low-foil']
		) )

		def pp ( order, path ):
			try:
				with open ( path, 'w' ) as f:
					for card in order:
						Con = self.Storages[nik][card]['count']
						Fol = self.Storages[nik][card]['foil']
						Nom = self.CardInfo[card]['name']['en']
						if Fol > 0:
							f.write ( f'{Fol} {Nom} {card} (foil)\n' )
						elif Con - Fol > 0:
							f.write ( f'{Con - Fol} {Nom} {card}\n' )
				
			except FileNotFoundError:
				print ( 'NOT FOUND ERROR' )
				return 1
			
		pp ( self.Storages[nik].Cards, destinations[1] )
		pp ( sorted_order, destinations[0] )

		return 0

	def update ( self ):
		self.CardInfo.update ( )

if __name__ == '__main__':
	C = Collection ( )
	C.add_storage ( [
			['BLB_TRADE','Storage/Boxes/Storage BLB TRADE.json'],
		  	['BLB_TOTAL','Storage/Boxes/Storage BLB TOTAL.json']
		] )

	C.diff ( ['BLB_TOTAL', 'BLB_TRADE'], 'Storage/BLB CUBE.json' )


	D = Collection ( )
	D.add_storage ( [
			['BLB_CUBE','Storage/BLB CUBE.json'],
			['BLB_CUBE_COMPLETE','Storage/BLB_CUBE_REQ.json']
		] )
	
	D.diff ( ['BLB_CUBE_COMPLETE','BLB_CUBE'], [ 'BUY_LIST', 'Storage/To Buy.json' ] )

	# D.format_collection_carmarket ( 'BUY_LIST', 'buy_list.cardmarket' )
