import sys
from Lib.Collection import *
from Lib.FetchImageMagic import *
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
from tkinter import scrolledtext
from tkinter import messagebox
import re

print ( f'Adding cards to {sys.argv[1]}' )

## open storage
Coll = Collection ( )
Cards = Coll.get_storage ( sys.argv[1] )
Coll.dump ( )

active_set = ''
total = 0

## -------------- ##
##    Formatto    ##
## -------------- ##
# 
# ADDING
# (1) Primo input deve essere ${set} ${number} [${count}] [f ${foil_count}]
# (2) Il Secondo può essere ${number} [${count}] [f${foil_count}]
# nota non usare lo spazio tra numero e f esempio: BLB 100 f10
# dove ${set} è estrapolato dal precedente comando.
#
# REMOVING
# (1) rm ${set} ${number} [${count}] [f ${foil_count}]
# (2) rm ${number} [${count}] [f${foil_count}]
# same usage as before
#
# UNDOING
# if you made a mistake use control+z to undo the last command
#
# se L'imput è vuoto chiude e salva il programma

## dont write to file until end
## take trace of commands and write at the end
## add and remove 

## add SETNAME COUNT FOIL
## rem SETNAME COUNT FOIL
## __UNDO__ ## redo is removing __UNDO__
commands_used = []

def parseCommand ( comm ) -> tuple[str,int,int]:
	global active_set
	card_name = ''
	count = 1
	foil_count = 0

	if comm == '':
		return ( 0,0,0 )
	
	_tokens = re.split ( ' ', comm )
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

undo_counter = 0
command_counters = 0

def processCommand ( _, type='_' ):
	global undo_counter
	global command_counters 
	if type == 'undo':
		## check if possible to undo
		if undo_counter + 1 > command_counters:
			return
		
		command.configure ( state ='normal' )
		command.insert ( tk.INSERT, f'__UNDO__\n' )
		command.configure ( state = 'disabled' )

		# remove last command
		log.configure ( state ='normal' )
		text = log.get( '0.0',tk.END )
		print ( f'"{text}"' )
		text_1 = ''
		index_of_almost_last_enter = text[::-1].find ( '\n', 3 )
		if index_of_almost_last_enter == -1:
			index_of_almost_last_enter = len (text)
		text_1 = text [:len (text) - index_of_almost_last_enter]
		print ( f'"{text_1} {index_of_almost_last_enter}"' )
		log.delete ( '0.0', 'end' )
		log.insert ( tk.INSERT, text_1 )
		log.configure ( state = 'disabled' )

		commands_used.append ( ['__UNDO__',text [len (text) - index_of_almost_last_enter:].strip ('\n')] )
		undo_counter += 1
		return
	if type == 'redo' and len (commands_used) > 0 and commands_used[-1][0] == '__UNDO__':
		command.configure ( state ='normal' )
		text = command.get( '0.0',tk.END )
		print ( f'"{text}"' )
		text = text.removesuffix ( '__UNDO__\n\n' )
		print ( f'"{text}"' )
		command.delete ( '0.0', 'end' )
		command.insert ( tk.INSERT, text )
		command.configure ( state = 'disabled' )
		
		removed_text = commands_used.pop ( )[1]
		log.configure ( state ='normal' )
		log.insert ( tk.INSERT, removed_text + '\n' )
		log.configure ( state = 'disabled' )

		undo_counter -= 1

		# recreate last command
		return
	if type == 'redo':
		return
	
	global active_set
	input_command = input_string.get ( )
	input_string.set ( '' )

	command_prefix = ''
	if input_command [:3] == 'rm ':
		command_prefix = 'rem'
		input_command = input_command.removeprefix ( 'rm ' )
	else:
		command_prefix = 'add'
	
	card_name, count, foil_count = parseCommand ( input_command )
	
	## safety checks
	if input_command == '' or card_name == 0:
		window.destroy ( )
		return
	
	if card_name == 'ERRORCARD':
		print ( 'ERROR CARD' )
		tk.messagebox.showinfo ( title=None, message=f'command {input_command} is wrong\n' )
		return
	
	try:
		info = Coll.CardInfo [card_name]
	except KeyError:
		print ( 'ERROR SET' )
		tk.messagebox.showinfo ( title=None, message=f'The set relative to {card_name} is incorrect' )
		return
	
	if info == 0:
		print ( 'ERROR NUMBER' )
		tk.messagebox.showinfo ( title=None, message=f'The card number for {card_name} is incorrect' )
		return
	
	## log operation
	new_command = f'{command_prefix} {card_name} {count} f{foil_count}'
	commands_used.append ( new_command )
	command_counters += 1

	command.configure ( state ='normal' )
	command.insert ( tk.INSERT, f'% {new_command}\n' )
	command.configure ( state = 'disabled' )

	log.configure ( state ='normal' )
	if ( foil_count > 0 ):
		log.insert ( tk.INSERT, f'{ '+' if command_prefix == 'add' else '-' } {foil_count}f {info['name']['en']}\n' )
	
	if ( count > 0 ):
		if ( count > 1):
			log.insert ( tk.INSERT, f'{ '+' if command_prefix == 'add' else '-' } {count}x {info['name']['en']}\n' )
		else:
			log.insert ( tk.INSERT, f'{ '+' if command_prefix == 'add' else '-' } {info['name']['en']}\n' )
	log.configure ( state = 'disabled' )

	## Display current card
	image = ImageTk.PhotoImage ( Image.open ( FetchImageMagic ( card_name, Coll ) ).resize((300, int(300*1.4))) )
	image_label.configure ( image=image )
	prices = Coll.CardInfo [card_name]['prices'][card_name]

	text = f'Price: {prices['low']:.2f}€, Foil: {prices['low-foil']:.2f}€'
	image_label_label.configure ( text=text )
	image_label.photo = image

def undo ( _ ): processCommand ( _, 'undo' )
def redo ( _ ) : processCommand ( _, 'redo' )

window = tk.Tk ( )
window.title ( f'Add Cards to {sys.argv[1]}' )
window.geometry ( '600x600' )
window.bind ( "<Control-KeyPress-z>", undo )
window.bind ( "<Control-KeyPress-r>", redo )

input_string = tk.StringVar ( )
input_field = ttk.Entry ( window, textvariable = input_string )
input_field.bind ( '<Return>', processCommand )
input_field.focus ( )
input_field.place ( relx=0.05, rely=0.9, relwidth=0.5, relheight=0.05 )

log = scrolledtext.ScrolledText( window, wrap = tk.WORD )
log.place ( relx=0.6, relwidth=0.35, rely=0.05, relheight=0.9 )
log.configure ( state ='disabled' )

command = scrolledtext.ScrolledText( window, wrap = tk.WORD )
command.place ( relx=0.05, relwidth=0.5, rely=0.8, relheight=0.1 )
command.configure ( state ='disabled' )

image_label = tk.Label( window )
image_label.place ( relx=0.05, rely=0, relwidth=0.5, relheight=0.8 )
image_label_label = tk.Label( window )
image_label_label.place ( relx=0.05, rely=0.75, relwidth=0.5, relheight=0.05 )

window.mainloop ( )

commands_to_apply = []
cc_undo = 0
for command in commands_used[::-1]:
	if command[0] == '__UNDO__':
		cc_undo += 1
		continue
	
	if cc_undo > 0:
		cc_undo -= 1
		continue

	commands_to_apply.append ( command )

print ( commands_to_apply )

for command in commands_to_apply:
	card_name, count, foil = parseCommand ( command [3:] )

	match command [:3]:
		case 'add':
			print ( Cards.add ( card_name, count, foil ) )
		case 'rem':
			print ( Cards.remove ( card_name, count, foil ) )

##save files
Cards.dump ( )
Coll.CardInfo.dump ( )
