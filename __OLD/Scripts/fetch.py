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
#	'prices' : { SetName : { 'eur':0, 'eur_foil':0, 'cardmarket': { 'id':0, 'prices':[...] } } }, 
# }
#
# You can get a specific card by the getitem [ ] operator or by the get_info function

import json
import requests
try:
	import __format_interface as form
except ModuleNotFoundError:
	import Scripts.__format_interface as form

class DataSet:
	Cards = {}
	Linker = {}

	def __init__ ( self, carmarket_path = '' ):
		self.Cardmarker = {}
		try:
			with open ( carmarket_path, 'r' ) as f:
				Cardmarket = json.load ( f )
			
			## reformat price data
			Data = { }
			for card in Cardmarket['priceGuides']:
				Data[card['idProduct']] = card

			self.Cardmarker = Data
		except FileNotFoundError:
			print ( 'CARDMARKET FILE NOT FOUND ERROR' )
		except json.JSONDecodeError:
			print ( 'CARDMARKET FILE DECODE ERROR' )

		self.Cardmarker [0] = {
			"idProduct": 0,
			"idCategory": 0,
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

	## both nead to succed
	## if 1 is returned there is an error
	def load ( self, files = ['DataSet.json','Linker.json'] ) -> int:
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
	def dump ( self, files = ['DataSet.json','Linker.json'] ) -> int:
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

	def __price_card ( self, cardeng ):
		SetName = form.format_name ( cardeng['set'], cardeng['collector_number'] )
		if ( SetName == 'ERRORCARD' ):
			print ( cardeng['name'], "IS NOT PARSABLE" )
			return 1

		try:
			self.Cards [ cardeng [ 'oracle_id' ] ] [ 'prices' ] [ SetName ] = { 'eur':0,'eur_foil':0,'cardmarket':'' }
		except KeyError: # card not in an alternative version
			return 1
		
		try:
			self.Cards [ cardeng [ 'oracle_id' ] ] ['prices'] [ SetName ] ['eur'] = float(cardeng['prices']['eur'])
		except KeyError: print ( 'PRICE Key Error on', cardeng['name'], cardeng['prices'] )
		except TypeError: print ( 'PRICE Type Error on', cardeng['name'] )
		except ValueError: print ( 'PRICE Value Error on', cardeng['name'] )
		
		try: 
			self.Cards [ cardeng [ 'oracle_id' ] ] ['prices'] [ SetName ] [ 'eur_foil' ] = float(cardeng['prices']['eur_foil'])
		except KeyError: print ( 'PRICE FOIL Key Error on', cardeng['name'], cardeng['prices'] )
		except TypeError: print ( 'PRICE FOIL Type Error on', cardeng['name'], cardeng['prices']['eur_foil'] )
		except ValueError: print ( 'PRICE FOIL Value Error on', cardeng['name'] )

		try:
			self.Cards [ cardeng [ 'oracle_id' ] ] ['prices'] [ SetName ] [ 'cardmarket' ] = cardeng['purchase_uris']['cardmarket']
		except KeyError: print ( 'CARDMARKET Key Error on', cardeng['name'] )

		self.Linker [ SetName ] = cardeng ['oracle_id']
		self.Linker [ cardeng['name'] ] = cardeng ['oracle_id']
		try:
			self.Linker [ self.Cards [ cardeng [ 'oracle_id' ] ] ['name']['it'] ] = cardeng ['oracle_id']
		except KeyError:
			## print ( f'Card {cardeng['name']} does not have an italian name' )
			pass

		# get carmarket id
		cardmarket = self.Cards [ cardeng [ 'oracle_id' ] ] ['prices'] [ SetName ] [ 'cardmarket' ]
		idd = ''
		for char in cardmarket.removeprefix ( "https://www.cardmarket.com/en/Magic/Products?idProduct=" ):
			if ( char in [f'{i}' for i in range (0,10)] ):
				idd += char
			else:
				break

		try:
			idd = int (idd)
		except TypeError:
			print ( SetName, "Error in cardmarket for ", self.Cards [ cardeng [ 'oracle_id' ] ][ 'name' ] )
			idd = 0
		except ValueError:
			print ( SetName, "Error in cardmarket for ", self.Cards [ cardeng [ 'oracle_id' ] ][ 'name' ] )
			idd = 0
		
		self.Cards [ cardeng [ 'oracle_id' ] ] ['prices'] [ SetName ] [ 'cardmarket' ] = self.Cardmarker[idd]

	def __format_card ( self, cardeng ):
		SetName = form.format_name ( cardeng['set'], cardeng['collector_number'] )
		if ( SetName == 'ERRORCARD' ):
			print ( cardeng['name'], "IS NOT PARSABLE", cardeng )
			return 1
		
		try:
			if cardeng [ 'oracle_id' ] in self.Cards:
				## print ( 'new version of ', self.Cards[cardeng [ 'oracle_id' ]]['name']['en'], SetName )
				self.Cards [ cardeng [ 'oracle_id' ] ] [ 'sets' ].append ( SetName )
				self.Cards [ cardeng [ 'oracle_id' ] ] [ 'prices' ] [ SetName ] = { 'eur':0,'eur_foil':0,'cardmarket':'' }
				self.__price_card ( cardeng )
				return
			else:
				self.Cards [ cardeng [ 'oracle_id' ] ] = {
					'name' : { 'en' : cardeng['name'] },
					'sets' : [ SetName ],
					'oracle' : { 'it': '', 'en' : '' },
					'type' : { 'it': '', 'en' : cardeng['type_line'] },
					'rarity' : cardeng['rarity'],
					'identity' : cardeng['color_identity'], # W
					'cost' : [ 0,"" ], # cmc, {2}{W}
					'prices' : { SetName : { 'eur':0,'eur_foil':0,'cardmarket':'' } },
				}
		except KeyError: ## lorwyin doblefaced shock lands error of no oracle_id
			return
		
		## setting oracle and mana_cost
		try: self.Cards [ cardeng [ 'oracle_id' ] ] ['oracle'] ['en'] = cardeng ['oracle_text']
		except KeyError: print ( 'ORACLE ENG Key Error on', cardeng['name'] )
		try: 
			self.Cards [ cardeng [ 'oracle_id' ] ] ['cost'] = [
				cardeng ['cmc'],
				cardeng ['mana_cost']
			]
		except KeyError: print ( 'MANA COST Key Error on', cardeng['name'] )

		self.__price_card ( cardeng )
	
	def __add_ita_card ( self, cardita ):## adding italian info
		try: self.Cards [ cardita [ 'oracle_id' ] ] ['name'] ['it'] = cardita ['printed_name']
		except KeyError: print ( 'NAME Key Error on', cardita['name'] )
		try: self.Cards [ cardita [ 'oracle_id' ] ] ['oracle'] ['it'] = cardita ['printed_text']
		except KeyError: print ( 'ORACLE Key Error on', cardita['name'] )
		try: self.Cards [ cardita [ 'oracle_id' ] ] ['oracle'] ['en'] = cardita ['oracle_text']
		except KeyError: print ( 'ORACLE ENG Key Error on', cardita['name'] )
		try: self.Cards [ cardita [ 'oracle_id' ] ] ['type'] ['it'] = cardita ['printed_type_line']
		except KeyError: print ( 'TYPE Key Error on', cardita['name'] )
		
		pass

	def fetch ( self, Set = '' ):
		print ( 'Fetching set: ', Set )
		landing = requests.get ( f'https://api.scryfall.com/sets/{Set}' )
		if ( 'status' in landing ):
			print ( f'SET {Set} NON EXISTANT' )
			return 1
		
		dataeng = requests.get ( landing.json () ['search_uri']).json ( )
		dataita = requests.get ( f'https://api.scryfall.com/cards/search?q=set:{Set}%20lang:it&order=set&' ).json ( )

		fetched_eng_data = { }
		fetched_ita_data = { }

		## fetch ita data
		try:
			while ( True ):
				for card in dataita [ 'data' ]:
					fetched_ita_data [ form.format_name ( Set, card['collector_number'] ) ] = card

				if ( not dataita['has_more'] ):
					break
				dataita = requests.get ( dataita['next_page'] ).json ( )
		except KeyError:
			print ( "no ita data" )
		
		## fetch eng data
		while ( True ):
			for card in dataeng [ 'data' ]:
				fetched_eng_data [ form.format_name ( Set, card['collector_number'] ) ] = card

			if ( not dataeng['has_more'] ):
				break
			dataeng = requests.get ( dataeng['next_page'] ).json ( )

		## add cards
		for card in fetched_eng_data:
			self.__format_card ( fetched_eng_data[card] )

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
			self.fetch ( item [:3] )
			return self.Cards [ self.Linker [ item ] ]


if __name__ == '__main__':
	cok = DataSet ( 'Carmarket_2025-12-03.json' )
	cok.fetch ( "BLB" )
	cok.dump ( )