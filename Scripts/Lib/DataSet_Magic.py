# ------------------------------------------------ #
# This file contains the Public DataSets interface #
# ------------------------------------------------ #
#
# You may use this file to fetch Scryfall cards and sets, it writes all the info in a Json file with structure:
#
# card = {
#	'name' : { 'en': "" },		# The name of the card, enventualy in more languages
#	'sets' : [ ],			# Where the card is printed in the format 'SET 0000' 
#	'oracle' : { 'en': "" },	# The oracle text eventualy translated
#	'type' : { 'en': "" },		# The card type line 
#	'rarity' : "",			# The rarity of the card
#	'identity' : "",		# Color identity
#	'cost' : [ 0,"" ],		# Card mana cost: [ cmc, mana cost ]
#					# Card prices based on version
#	'prices' : { SetName : { 'id':0, 'prices':[...] } }
					# there id is the cardmarket card id
#	}
#	'images' : { SetName : '' }
#	'art_crop' : { SetName : '' }
#
# You can get a specific card by the getitem [ ] operator or by the get_info function

import json
import requests
try:
	import __format_interface as form
except ModuleNotFoundError:
	import Lib.__format_interface as form

class DataSet:
	Cards = {}
	Linker = {}

	def __cardmarket_parse ( self, carmarket_path = '' ):
		self.Cardmarker = {}
		empty_item = {
			"id": 0,
			"avg": 0.0,
			"low": 0.0,
			"trend": 0.0,
			"avg1": 0.0,
			"avg7": 0.0,
			"avg30": 0.0,
			"avg-foil": 0.0,
			"low-foil": 0.0,
			"trend-foil": 0.0,
			"avg1-foil": 0.0,
			"avg7-foil": 0.0,
			"avg30-foil": 0.0
		}

		errors = 0
		parsed = 0

		try:
			with open ( carmarket_path, 'r' ) as f:
				Cardmarket = json.load ( f )
			
			## reformat price data
			for card in Cardmarket['priceGuides']:
				try:
					self.Cardmarker[card['idProduct']] = {
						"id": int ( card['idProduct'] ),
						"avg": float ( card ["avg"] ),
						"low": float ( card ["low"] ),
						"trend": float ( card ["trend"] ),
						"avg1": float ( card ["avg1"] ),
						"avg7": float ( card ["avg7"] ),
						"avg30": float ( card ["avg30"] ),
						"avg-foil": float ( card ["avg-foil"] ),
						"low-foil": float ( card ["low-foil"] ),
						"trend-foil": float ( card ["trend-foil"] ),
						"avg1-foil": float ( card ["avg1-foil"] ),
						"avg7-foil": float ( card ["avg7-foil"] ),
						"avg30-foil": float ( card ["avg30-foil"] )
					}
					parsed += 1
				except TypeError:
					# Custom things or not yet released
					self.Cardmarker[card['idProduct']] = empty_item
					self.Cardmarker[card['idProduct']]['id'] = card['idProduct']
					errors += 1
					pass
				except KeyError:
					# Custom things or not yet released
					self.Cardmarker[card['idProduct']] = empty_item
					self.Cardmarker[card['idProduct']]['id'] = card['idProduct']
					errors += 1
					pass
		except FileNotFoundError:
			print ( 'CARDMARKET FILE NOT FOUND ERROR' )
		except json.JSONDecodeError:
			print ( 'CARDMARKET FILE DECODE ERROR' )

		# print ( 'parsed items:', parsed )
		# print ( 'errors:', errors )

		# in case of unrecongized card
		self.Cardmarker [0] = empty_item

	def __init__ ( self, carmarket_path = '' ):
		self.__cardmarket_parse ( carmarket_path )

	## both nead to succed
	## if 1 is returned there is an error
	def load ( self, files = 
	   ['Data/DataSets/DataSet_Magic.json','Data/DataSets/Linker_Magic.json'] ) -> int:
		try:
			with open ( files[0], 'r' ) as f:
				self.Cards = json.load ( f )
			with open ( files[1], 'r' ) as f:
				self.Linker = json.load ( f )
		except FileNotFoundError:
			print ( 'NOT FOUND ERROR' )
			return 1
		except json.JSONDecodeError:
			print ( 'DECODE ERROR' )
			return 1
		return 0
	
	## saved the database
	def dump ( self, files = 
	   ['Data/DataSets/DataSet_Magic.json','Data/DataSets/Linker_Magic.json'] ) -> int:
		try:
			with open ( files[0], 'w' ) as f:
				json.dump ( self.Cards, f,indent= 8 )
			with open ( files[1], 'w' ) as f:
				json.dump ( self.Linker, f,indent= 8 )
		except FileExistsError or FileNotFoundError:
			print ( 'FILE ERROR' )
			return 1
		except json.JSONDecodeError:
			print ( 'DATABASE DECODING ERROR' )
			return 1
		return 0

	def __price_card ( self, cardeng, SetName ):
		# get carmarket id
		cardmarket = cardeng['purchase_uris']['cardmarket']
		idd = ''
		for char in cardmarket.removeprefix ( "https://www.cardmarket.com/en/Magic/Products?idProduct=" ):
			if ( char in [f'{i}' for i in range (0,10)] ):
				idd += char
			else:
				break

		try:
			idd = int (idd)
		except TypeError:
			print ( SetName, "Error in cardmarket for ", self.Cards [ cardeng [ 'oracle_id' ] ][ 'name' ], cardmarket )
			idd = 0
		except ValueError:
			print ( SetName, "Error in cardmarket for ", self.Cards [ cardeng [ 'oracle_id' ] ][ 'name' ], cardmarket )
			idd = 0
		
		self.Cards [ cardeng [ 'oracle_id' ] ] ['prices'] [ SetName ] = self.Cardmarker[idd]

	def __format_card ( self, cardeng ):
		SetName = form.format_name ( cardeng['set'], cardeng['collector_number'] )

		if ( SetName == 'ERRORCARD' ):
			print ( cardeng['name'], "IS NOT PARSABLE" )
			return 1
		
		try:
			if cardeng [ 'oracle_id' ] in self.Cards:
				## print ( 'new version of ', self.Cards[cardeng [ 'oracle_id' ]]['name']['en'], SetName )
				self.Cards [ cardeng [ 'oracle_id' ] ] [ 'sets' ].append ( SetName )
				self.Cards [ cardeng [ 'oracle_id' ] ] [ 'prices' ] [ SetName ] = { }
				self.Linker [ SetName ] = cardeng ['oracle_id']
				self.__price_card ( cardeng, SetName )
				try: ## add arts
					self.Cards [ cardeng [ 'oracle_id' ] ] [ 'images' ] [ SetName ] = cardeng['image_uris']['large']
					self.Cards [ cardeng [ 'oracle_id' ] ] [ 'art_crop' ] [ SetName ] = cardeng['image_uris']['art_crop']
				except KeyError:
					imm = cardeng['card_faces'][0]['image_uris']
					self.Cards [ cardeng [ 'oracle_id' ] ] [ 'images' ] [ SetName ] = imm['large']
					self.Cards [ cardeng [ 'oracle_id' ] ] [ 'art_crop' ] [ SetName ] = imm['art_crop']
				return 0
			else:
				self.Cards [ cardeng [ 'oracle_id' ] ] = {
					'name' : { 'en' : cardeng['name'] },
					'sets' : [ SetName ],
					'oracle' : { 'it': '', 'en' : '' },
					'type' : { 'it': '', 'en' : cardeng['type_line'] },
					'rarity' : cardeng['rarity'],
					'identity' : cardeng['color_identity'], # W
					'cost' : [ 0,"" ], # cmc, {2}{W}
					'prices' : { SetName : self.Cardmarker[0] },
					'images' : { },
					'art_crop': { }
				}
		except KeyError:
			print ( 'unkonw error' )
			return 1

		try:
			self.Cards [ cardeng [ 'oracle_id' ] ] [ 'images' ] [ SetName ] = cardeng['image_uris']['large']
			self.Cards [ cardeng [ 'oracle_id' ] ] [ 'art_crop' ] [ SetName ] = cardeng['image_uris']['art_crop']

		except KeyError: ## lorwyin doblefaced shock lands error of no oracle_id
			## assume it is double faced card
			try:
				imm = cardeng['card_faces'][0]['image_uris']
				self.Cards [ cardeng [ 'oracle_id' ] ] [ 'images' ] [ SetName ] = imm['large']
				self.Cards [ cardeng [ 'oracle_id' ] ] [ 'art_crop' ] [ SetName ] = imm['art_crop']
			except KeyError:
				print ( 'unkonwn card type' )
				return 1
		
		## setting oracle and mana_cost
		try: 
			self.Cards [ cardeng [ 'oracle_id' ] ] ['oracle'] ['en'] = cardeng ['oracle_text']
		except KeyError: 
			print ( 'ORACLE ENG Key Error on', cardeng['name'] )
		
		try: 
			self.Cards [ cardeng [ 'oracle_id' ] ] ['cost'] = [
				cardeng ['cmc'],
				cardeng ['mana_cost']
			]
		except KeyError: 
			print ( 'MANA COST Key Error on', cardeng['name'] )

		self.__price_card ( cardeng, SetName )
 
		# adding to linker
		self.Linker [ SetName ] = cardeng ['oracle_id']
		self.Linker [ cardeng['name'] ] = cardeng ['oracle_id']
		return 0
	
	def __add_ita_card ( self, cardita ): ## adding italian info
		try: self.Cards [ cardita [ 'oracle_id' ] ] ['name'] ['it'] = cardita ['printed_name']
		except KeyError: print ( 'NAME Key Error on', cardita['name'] )
		try: self.Cards [ cardita [ 'oracle_id' ] ] ['oracle'] ['it'] = cardita ['printed_text']
		except KeyError: print ( 'ORACLE Key Error on', cardita['name'] )
		try: self.Cards [ cardita [ 'oracle_id' ] ] ['type'] ['it'] = cardita ['printed_type_line']
		except KeyError: print ( 'TYPE Key Error on', cardita['name'] )
		
		# adding to linker
		try: self.Linker [ cardita ['printed_name'] ] = cardita ['oracle_id']
		except KeyError: print ( 'NAME ENG Key Error on', cardita['name'] )

	def fetch ( self, Set = '' ): 
		print ( 'Fetching set: ', Set )
		headers = {
			"User-Agent": "Collection Manager/1.1"
		}
		landing = requests.get ( 
			f'https://api.scryfall.com/sets/{Set}',
			headers=headers
		)
		if ( 'status' in landing ):
			print ( f'SET {Set} NON EXISTANT' )
			return 1
		print ( f'"https://api.scryfall.com/sets/{Set}"' )
		print ( landing.json ( ) )
		
		dataeng = requests.get ( landing.json () ['search_uri'], headers=headers ).json ( )
		dataita = requests.get ( f'https://api.scryfall.com/cards/search?q=set:{Set}%20lang:it&order=set&', headers=headers ).json ( )

		fetched_eng_data = { }
		fetched_ita_data = { }

		## fetch ita data
		try:
			while ( True ):
				for card in dataita [ 'data' ]:
					fetched_ita_data [ form.format_name ( Set, card['collector_number'] ) ] = card

				if ( not dataita['has_more'] ):
					break
				dataita = requests.get ( dataita['next_page'], headers=headers ).json ( )
		except KeyError:
			print ( "no ita data" )
		
		## fetch eng data
		while ( True ):
			for card in dataeng [ 'data' ]:
				fetched_eng_data [ form.format_name ( Set, card['collector_number'] ) ] = card

			if ( not dataeng['has_more'] ):
				break
			dataeng = requests.get ( dataeng['next_page'], headers=headers ).json ( )

		## add cards
		for card in fetched_eng_data:
			self.__format_card ( fetched_eng_data[card] )
			print ( card )
			try:
				self.__add_ita_card ( fetched_ita_data[card] )
			except KeyError:
				pass ## not existing italian version

	def get_info ( self, Set, number = -1 ):
		if number == -1:
			# no safty
			return self.Cards [ self.Linker [Set] ]
		
		# if card not in set begin fetcing
		name = form.format_name ( Set, number )
		if name == 'ERRORCARD':
			print ( 'error during parsing card', Set, number )
			return 1
		
		if name in self.Linker:
			return self.Cards [ self.Linker [name] ]
		else:
			self.fetch ( Set )
			try:
				return self.Cards [ self.Linker [name] ]
			except KeyError:
				print ( 'This card does not exist', Set, number )
	
	def __getitem__ ( self, item ):
		try:
			return self.Cards [ self.Linker [ item ] ]
		except:
			## fetch
			print ( item )
			self.fetch ( item.split(' ')[0] )
			try:
				return self.Cards [ self.Linker [item] ]
			except KeyError:
				print ( 'This card does not exist', item )
				return 0

	def update ( self, carmarket_path='Data/CardMarket/Carmarket_Magic.json' ):
		self.__cardmarket_parse ( carmarket_path )
		for card in self.Cards:
			for setName in self.Cards [ card ] ['prices']:
				self.Cards [ card ] ['prices'] [ setName ] = self.Cardmarker [
					self.Cards [ card ] ['prices'] [ setName ] ['id']
				]

if __name__ == '__main__':
	cok = DataSet ( 'Data/CardMarket/Carmarket_Magic_2025-11-18.json' )
	cok.fetch ( "BLB" )
	print ( cok ['BLB 0100'] )
	cok.update ( 'Data/CardMarket/Carmarket_Magic_2026-04-19.json' )
	print ( cok ['BLB 0100'] )
	cok.dump ( )
