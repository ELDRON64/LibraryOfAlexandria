import sys
from Lib.Collection import *
from Lib.FetchImageMagic import *
from Lib.GuiHelper import *
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
from tkinter import scrolledtext
from tkinter import messagebox
import re

card_info = DataSet ( 'Data/CardMarket/Carmarket_Magic.json' )
card_info.load ( )
cards = Collection ( ).get_storage ( sys.argv[1] )

active_set = ''

commands_used = []
undo_counter = 0
command_counters = 0

def parseCommand ( comm ) -> tuple[str,int,int]:
	global active_set
	card_name = ''
	count = 1
	foil_count = 0

	if comm == '':
		return ( 0,0,0 )
	
	_tokens = re.split ( '[ \/]', comm )
	tokens = []
	for to in _tokens: 
		if to != '':
			tokens.append ( to )

	if tokens[0].isnumeric ( ) and active_set != '': ## (2)
		card_name = form.format_name ( active_set, tokens[0] )

		try:
			if tokens[1].isnumeric ( ):
				count = int ( tokens[1] )
			elif tokens[1] == 'f':
				foil_count = 1
				count = 0
			elif tokens[1][0] == 'f':
				foil_count = int ( tokens[1][1:] )
				count = 0
			
			if tokens[2][0] == 'f':
				foil_count = int ( tokens[3][1:] )
		except ValueError:
			tk.messagebox.showerror ( title=None, message=f'Insering wrong numbers {comm}' )
		except IndexError:
			pass # for non additional arguments
	else:
		try:
			card_name = form.format_name ( tokens[0], tokens[1] )
			active_set = tokens[0]

			if tokens[2].isnumeric ( ):
				count = int ( tokens[2] )
			elif tokens[2][0] == 'f':
				foil_count = int ( tokens[2][1:] )
				count = 0
			
			if tokens[3][0] == 'f':
				foil_count = int ( tokens[3][1:] )
		except ValueError:
			tk.messagebox.showerror ( title=None, message=f'Insering wrong numbers {comm}' )
		except IndexError:
			pass # for non additional arguments

	return ( card_name, count, foil_count )

def processCommand ( _, type ):
	print ( type )
	global undo_counter
	global command_counters 

	if type == 'undo':
		## check if possible to undo
		if undo_counter + 1 > command_counters:
			return
		
		GUI.command.log.configure ( state ='normal' )
		GUI.command.log.insert ( tk.INSERT, f'__UNDO__\n' )
		GUI.command.log.configure ( state = 'disabled' )

		commands_used.append ( ['__UNDO__',text [len (text) - 0:].strip ('\n')] )
		undo_counter += 1
		return
	if type == 'redo' and len (commands_used) > 0 and commands_used[-1][0] == '__UNDO__':
		GUI.command.log.configure ( state ='normal' )
		text = GUI.command.log.get( '0.0',tk.END )
		print ( f'"{text}"' )
		text = text.removesuffix ( '__UNDO__\n\n' )
		print ( f'"{text}"' )
		GUI.command.log.delete ( '0.0', 'end' )
		GUI.command.log.insert ( tk.INSERT, text )
		GUI.command.log.configure ( state = 'disabled' )

		undo_counter -= 1

		# recreate last command
		return
	if type == 'redo':
		return
	
	global active_set
	input_command = type

	command_prefix = ''
	if input_command [:3] == 'rm ':
		command_prefix = 'rem'
		input_command = input_command.removeprefix ( 'rm ' )
	else:
		command_prefix = 'add'
	
	card_name, count, foil_count = parseCommand ( input_command )
	
	## safety checks
	if input_command == '' or card_name == 0:
		# window.destroy ( )
		return
	
	if card_name == 'ERRORCARD':
		print ( 'ERROR CARD' )
		tk.messagebox.showinfo ( title=None, message=f'command {input_command} is wrong\n' )
		return
	
	try:
		info = card_info [card_name]
	except KeyError:
		print ( 'ERROR SET' )
		tk.messagebox.showinfo ( title=None, message=f'The set relative to {card_name} is incorrect' )
		return
	
	if info == 0:
		print ( 'ERROR NUMBER' )
		tk.messagebox.showinfo ( title=None, message=f'The card number for {card_name} is incorrect' )
		return
	
	## execute operation
	match command_prefix:
		case 'add':
			ee = cards.add ( card_name, count, foil_count )
		case 'rem':
			ee = cards.remove ( card_name, count, foil_count )
	
	if ( ee != card_name ):
		print ( ee )
		return
	new_command = f'{command_prefix} {card_name} {count} f{foil_count}'
	commands_used.append ( new_command )
	command_counters += 1

	GUI.command.log.configure ( state ='normal' )
	GUI.command.log.insert ( tk.INSERT, f'% {new_command}\n' )
	GUI.command.log.configure ( state = 'disabled' )

	## Display current card
	GUI.set_active_card ( card_name )
	GUI.load_cards ( ) 

def undo ( _ ): processCommand ( _, 'undo' )
def redo ( _ ) : processCommand ( _, 'redo' )

class GUI:
	@staticmethod
	def cover_image (img, w, h):
		img_ratio = img.width / img.height
		target_ratio = w / h

		if img_ratio > target_ratio:
			# troppo larga → taglia lati
			new_height = h
			new_width = int(h * img_ratio)
		else:
			# troppo alta → taglia sopra/sotto
			new_width = w
			new_height = int(w / img_ratio)

		img = img.resize((new_width, new_height), Image.LANCZOS)

		left = (new_width - w) // 2
		top = (new_height - h) // 2

		return img.crop((left, top, left + w, top + h))

	def __init__ ( self, game = 'magic' ):
		GUI.window = tk.Tk ( )
		GUI.window.title ( f'Add Cards to {sys.argv[1]}' )
		GUI.window.geometry ( '900x900' )
		GUI.window.bind ( "<Control-KeyPress-z>", undo )
		GUI.window.bind ( "<Control-KeyPress-r>", redo )

		GUI.game = game
		GUI.cards_per_page = 50

		GUI.basic ( )
		GUI.command ( )
		GUI.cards_list ( )

		GUI.load_cards ( )

	def basic ( ):
		GUI.basic.canvas = tk.Canvas ( GUI.window, bg = "#232323", height=900, width=900 )
		GUI.basic.canvas.pack ( )

		GUI.basic.cards_list = tk.Frame ( GUI.basic.canvas )
		GUI.basic.cards_list.place ( relheight= 0.92, relwidth= 0.4, relx = 0.04, rely = 0.04 )

		GUI.basic.card_display = tk.Canvas ( GUI.basic.canvas )
		GUI.basic.card_display.place ( relheight= 0.62, relwidth= 0.48, relx = 0.48, rely = 0.04 )
		
		GUI.basic.command_panel = tk.Frame ( GUI.basic.canvas )
		GUI.basic.command_panel.place ( relheight= 0.26, relwidth= 0.48, relx = 0.48, rely = 0.7  )

	def command ( ):
		GUI.command.string = tk.StringVar ( )
		GUI.command.input_field = ttk.Entry ( GUI.basic.command_panel, textvariable = GUI.command.string )
		c = lambda x : ( processCommand ( '', GUI.command.string.get() ), GUI.command.string.set('') )
		d = lambda x : ( processCommand ( '', 'rm ' + GUI.command.string.get() ), GUI.command.string.set('') )
		GUI.command.input_field.bind ( '<Return>', c )
		GUI.command.input_field.bind ( '<KP_Enter>', c )
		GUI.command.input_field.bind ( '<KP_Subtract>', d )
		GUI.command.input_field.focus ( )
		GUI.command.input_field.place ( relx=0.0, rely=0.8, relwidth=1, relheight=0.2 )
		
		GUI.command.log = scrolledtext.ScrolledText( GUI.basic.command_panel, wrap = tk.WORD )
		GUI.command.log.place ( relx=0.03, relwidth=0.94, rely=0.05, relheight=0.7 )
		GUI.command.log.configure ( state ='disabled' )

	def cards_list ( ):
		GUI.cards_list.page = 0
		GUI.cards_list.search_query = tk.StringVar ( )
		GUI.cards_list.search_box = ttk.Entry ( GUI.basic.cards_list, textvariable=GUI.cards_list.search_query )
		GUI.cards_list.scrollcontainer = tk.Canvas ( GUI.basic.cards_list )
		GUI.cards_list.scrollelement = tk.Frame ( GUI.cards_list.scrollcontainer )
		GUI.cards_list.scrollbar = ttk.Scrollbar ( 
				GUI.basic.cards_list, 
				orient="vertical", 
				command=GUI.cards_list.scrollcontainer.yview
			)
		
		GUI.cards_list.scrollelement.bind (
				"<Configure>",
				lambda e: GUI.cards_list.scrollcontainer.configure (
						scrollregion=GUI.cards_list.scrollcontainer.bbox("all")
					)
				)
		
		GUI.cards_list.search_box.bind (
				"<Enter>",
				lambda e: GUI.load_cards ( '-1' )
		)

		GUI.cards_list.scrollcontainer.create_window(
			(0, 0),
			window=GUI.cards_list.scrollelement,
			anchor="nw"
		)

		GUI.cards_list.scrollcontainer.configure ( yscrollcommand = GUI.cards_list.scrollbar.set )

		GUI.cards_list.search_box.pack ( fill='x' )
		GUI.cards_list.scrollcontainer.pack ( side="left", fill="both", expand=True )
		GUI.cards_list.scrollbar.pack ( side="right", fill="y" )
		GUI.increment_value ( GUI.basic.cards_list, 180,798, '', page=True )

	def display_page ( inc = 0 ):
		print ( 'paging',inc )
		GUI.cards_list.page += inc
		if GUI.cards_list.page < 0:
			GUI.cards_list.page = 0
			return
		if GUI.cards_list.page > len (cards.Cards) // GUI.cards_per_page:
			GUI.cards_list.page -= 1
			return

		GUI.load_cards ( '-1' )

		GUI.t1.config ( text = f'{GUI.cards_list.page}')


	def increment_value ( canvas, x, y, card_name, dx = 70, dy = 20, foil = True, page = False ):
		_canvas = tk.Canvas ( canvas, height=dy,width=dx )

		if not page:
			up = lambda : processCommand ( '', f'{card_name} {'f' if foil else '' }1')
			down = lambda : processCommand ( '', f'rm {card_name} {'f' if foil else '' }1')
		else:
			up = lambda : GUI.display_page ( 1 )
			down = lambda : GUI.display_page ( -1 )

		b1 = tk.Button ( _canvas, text = '-', borderwidth=0, font=(("Courier New"), 30), command=down )
		b2 = tk.Button ( _canvas, text = '+', borderwidth=0, font=(("Courier New"), 30), command=up )

		if foil and not page:
			t1 = tk.Label ( _canvas, text = f'{cards[card_name]['foil']}', bg="#808080" )
		elif page:
			t1 = tk.Label ( _canvas, text = f'{GUI.cards_list.page}', bg="#808080" )
			GUI.t1 = t1
			print ( 'paged')
		else:
			t1 = tk.Label ( _canvas,
		   			text = f'{cards[card_name]['count']-cards[card_name]['foil']}',
		    			bg="#808080" )

		b1.place ( relheight=1,relwidth=0.3,relx=0,rely=0 )
		b2.place ( relheight=1,relwidth=0.3,relx=0.7,rely=0 )
		t1.place ( relheight=1,relwidth=0.4,relx=0.3,rely=0 )

		_canvas.place ( x=x-dx/2, y=y )

	def set_active_card ( card_name ):
		full_name = card_info [ card_name ]['name']['en']
		number = cards [ card_name ]
		price = card_info [ card_name ]['prices'][ card_name ]
		immm = Image.open ( FetchImageMagic ( card_name,card_info ) )
		card_image = ImageTk.PhotoImage ( GUI.cover_image (immm,300, int(300*1.4)) )

		for widget in GUI.basic.card_display.winfo_children ( ):
			widget.destroy( )
		
		canvas = tk.Canvas ( GUI.basic.card_display )
		canvas.place ( relheight=1,relwidth=1,relx=0,rely=0 )

		name = tk.Label ( canvas, text=full_name )
		name.place ( x=216, y=33/2, anchor='center')
		
		label = tk.Label ( canvas, image=card_image )
		label.place ( x=66, y=33 )

		GUI.increment_value ( canvas, 130,470, card_name, foil=False )
		GUI.increment_value ( canvas, 302,470, card_name )

		label = tk.Label ( canvas, text = f'low-foil: {price [ 'low-foil' ]}€ avg: {price['trend-foil']}' )
		label.place ( x=302, y=510, anchor='center')
		label = tk.Label ( canvas, text = f'low: {price [ 'low' ]}€ avg: {price['trend']}' )
		label.place ( x=130, y=510, anchor='center')

		canvas.immage = card_image
	
	def delete_card ( self, card_name ):
		pass

	def text_outlined ( canvas, text, x, y, thickness = 1, anchor = 'nw' ):
		for dx, dy in [(-thickness,0), (thickness,0), (0,-thickness), (0,thickness)]:
			canvas.create_text (
				x + dx,
				y + dy,
				text=text,
				fill="black",
				anchor=anchor
			)
		canvas.create_text (
			x,
			y,
			text=text,
			fill="white",
			anchor=anchor
		)

	def create_card_ref ( card_name = 'BLB 0001' ):
		full_name = card_info [ card_name ]['name']['en']
		number = cards [ card_name ]
		price = card_info [ card_name ]['prices'][ card_name ]
		immm = Image.open ( FetchImageMagic ( card_name,card_info,True ) )
		card_image = ImageTk.PhotoImage ( GUI.cover_image (immm,340,60) )
		
		#out = BytesIO ( )
		#cairosvg.svg2png ( url = GetSetIcon ( card_name ), write_to = out )
		#immm = Image.open ( out )
		#set_sybol = ImageTk.PhotoImage ( GUI.cover_image (immm,20,20) )

		change_callback = lambda x : GUI.set_active_card ( card_name )

		canvas = tk.Canvas ( GUI.cards_list.scrollelement, height=60,width=345 )

		canvas.bind ( "<Button-1>", change_callback )
		canvas.create_image ( 0, 0, image=card_image, anchor="nw" )

		GUI.text_outlined ( canvas, full_name, 10,10 )
		GUI.text_outlined ( canvas, 
		     f'{number['count']-number['foil']}x({price['low']:.2f}€) {number['foil']}f({price['low-foil']:.2f}€) = {(number['count']-number['foil'])*price['low']+number['foil']*price['low-foil']:.2f}€'
		     , 330,55, anchor='se' )

		# canvas.create_image ( 10, 50, image=set_sybol, anchor="sw" )
		def nnnnn ( x ):
			try:
				return str(int(x))
			except:
				return x
		GUI.text_outlined ( canvas, f'{" ".join ( map ( nnnnn, card_name.split(" ") ) )}', 10,55,anchor='sw' )

		canvas.pack ( fill="x",padx=5 )
		canvas.immage = card_image

	def load_cards ( query = ' ' ):
		if query == '-1':
			query = GUI.cards_list.search_query.get ( )
			GUI.cards_list.search_query.set ( '' )
		print ( f'reloading cards {query}')
		for widget in GUI.cards_list.scrollelement.winfo_children ( ):
			widget.destroy( )

		for i,card in enumerate ( cards.Cards ):
			if not ( i > GUI.cards_list.page * GUI.cards_per_page and i < ( GUI.cards_list.page + 1 ) * GUI.cards_per_page ):
				continue
			name = f'{card} {card_info[card]['name']['en']}'
			print ( name )
			if query in name:
				GUI.create_card_ref ( card )
		
	def loop ( self ):
		self.window.mainloop ( )

	pass

## on call
aaa = GUI ( )
aaa.loop ( )

answer = messagebox.askyesno( "Save?", message='Save changes?' )

if answer:
	cards.dump ( )

card_info.dump ( )



