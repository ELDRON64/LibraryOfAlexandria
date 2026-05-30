def format_name ( set = '', number = '' ) -> str:
	nn = lambda x : ( set + ' ' + ( f'{x}' if x > 999 else (
		f'0{x}' if x > 99 else (
			f'00{x}' if x > 9 else f'000{x}'
		)
	) ) ).upper ( )

	try:
		return nn ( int(number) )
	except ValueError:
		try:
			return nn ( int (number[:-1])) # remove last caracter maybe 204f or shit
		except ValueError:
			print ( 'BAD CARD NUMBER', set, number )
			return 'ERRORCARD'