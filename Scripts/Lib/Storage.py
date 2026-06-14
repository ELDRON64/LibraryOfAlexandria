try:
	import __format_interface as form
except ModuleNotFoundError:
	import Lib.__format_interface as form
import json

# ------------------------------------------------------------- #
# This file gives an interface to acces the individual storages #
# ------------------------------------------------------------- #
# Note that the count includes the foil so 'count' = 'foil' + 'non-foil' 

class Storage:
	Cards = {}
	Game = ''

	def __init__ ( self, _path = '' ):
		self.path = _path
		self.load ( )
		pass

	def __init__ ( self, _path ='', _game = 'Magic' ):
		self.path = _path
		self.load ( )
		self.Game = _game
		pass

	def __repr__ ( self ):
		s = lambda x : self.Cards[x]['count']

		c = 0
		for x in self.Cards:
			c += s( x )

		return f"[ {self.path} : {self.Game} {c} cards ] "

	def load ( self, file = 0 ):
		if file == 0:
			file = self.path
		
		if file == "":
			return 2

		try:
			with open ( file, 'r' ) as f:
				loaded = json.load ( f )
				self.Cards = loaded['cards']
				self.Game = loaded['game']
		except FileNotFoundError:
			print ( 'NOT FOUND ERROR', file )
			return 1
		except json.JSONDecodeError:
			print ( 'DECODE ERROR' )
			return 1
		return 0

	def dump ( self, file = 0 ):
		if file == 0:
			file = self.path

		# order
		sorted_names = sorted ( self.Cards )
		sorted_cards = { card : self.Cards[card] for card in sorted_names }

		try:
			with open ( file, 'w' ) as f:
				json.dump ( {	'game' : self.Game,
		 				'cards' : sorted_cards 
						}, f, indent= 8 )
		except FileExistsError or FileNotFoundError:
			print ( 'FILE ERROR' )
			return 1
		except json.JSONDecodeError:
			print ( 'DATABASE DECODING ERROR' )
			return 1
		return 0
	
	def get_path ( self ):
		return self.path

	@staticmethod
	def format_name ( set = '', number = '' ) -> tuple[ str, int, int ]:
		## splice
		splice = number.split ( ' ' )

		nn = lambda x : form.format_name ( set, x )

		try:
			if len ( splice ) == 1:
				if splice [0][-1] == 'f':
					return ( nn(int(splice[0][0:-1])),1,1 )
				else:
					return ( nn(int(splice[0])),1,0 )
			else:
				if splice [0][-1] == 'f':
					return ( nn(int(splice[0][0:-1]))
					,int(splice[1]),int(splice[1]) )
				else:
					return ( nn(int(splice[0])),int(splice[1]),0 )
		except ValueError:
			print ( f'number {number} incorrect' )

	def add_number ( self, set, number ):
		(name,count,foil) = self.format_name ( set, number )

		if name in self.Cards:
			self.Cards [ name ] [ 'count' ] += count
			self.Cards [ name ] [ 'foil' ] += foil
		else:
			self.Cards [ name ] = {
				'count' : count,
				'foil' : foil
			}
		
		return name
	def add ( self, name:str , count:int, foil:int ):
		if name in self.Cards:
			self.Cards [ name ] [ 'count' ] += count + foil
			self.Cards [ name ] [ 'foil' ] += foil
		else:
			self.Cards [ name ] = {
				'count' : count + foil,
				'foil' : foil
			}
		
		return name

	def remove ( self, name, count, foil, ignore_foiling = False ):
		## print ( f'removing {name} {count} of with foils {foil}')
		if name in self.Cards:
			self.Cards [ name ] [ 'count' ] -= count
			self.Cards [ name ] [ 'foil' ] -= foil

			if self.Cards [ name ] [ 'count' ] == 0:
				del self.Cards [ name ]
				return name
			elif self.Cards [ name ] [ 'count' ] < 0:
				self.Cards [ name ] [ 'count' ] += count
				self.Cards [ name ] [ 'foil' ] += foil
				return 'removing to much cards'
			elif self.Cards [ name ] [ 'foil' ] < 0 and not ignore_foiling:
				self.Cards [ name ] [ 'count' ] += count
				self.Cards [ name ] [ 'foil' ] += foil
				return f'removed to much foils {foil}'
			else:
				return name
		else:
			return 'No such card'
	def remove_number ( self, set, number ):
		(name,count,foil) = self.format_name ( set, number )
		
		if name in self.Cards:
			self.Cards [ name ] [ 'count' ] -= count
			self.Cards [ name ] [ 'foil' ] -= foil

			if self.Cards [ name ] [ 'count' ] == 0:
				del self.Cards [ name ]
				return name
			elif self.Cards [ name ] [ 'count' ] < 0:
				self.Cards [ name ] [ 'count' ] += count
				self.Cards [ name ] [ 'foil' ] += foil
				return 'removing to much cards'
			elif self.Cards [ name ] [ 'foil' ] < 0:
				self.Cards [ name ] [ 'count' ] += count
				self.Cards [ name ] [ 'foil' ] += foil
				return 'removed to much foils'
			else:
				return name
		else:
			return 'No such card'

	def have ( self, Set, number ):
		name = form.format_name ( Set, number )
		if name in self.Cards:
			print ( f'You have {self.Cards [ name ] [ 'count' ]} of witch {self.Cards [ name ] [ 'foil' ]}' )
			return self.Cards [ name ]
		else:
			return 0
		
	def __getitem__ ( self, item ):
		try:
			return self.Cards [item]
		except:
			return {'count':0,'foil':0}
